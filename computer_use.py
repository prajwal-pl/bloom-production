from dotenv import load_dotenv
from config import daytona_config, api_key
from daytona import Daytona
from daytona.v2 import ComputerUseMouseButton, ComputerUseScrollDirection
from urllib.parse import urlsplit, quote
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
import time
import webbrowser

load_dotenv()


class DaytonaComputerUse:
    def __init__(
        self,
        sandbox_id: str | None = None,
        auto_open_vnc: bool = True,
    ) -> None:
        self.daytona = Daytona(config=daytona_config)
        if sandbox_id:
            self.sandbox = self.daytona.v2.get(sandbox_id)
        else:
            self.sandbox = self.daytona.v2.create()

        # Start the desktop (Xvfb, xfce4, x11vnc)
        self.sandbox.computer_use.start()

        # Wait for desktop to be ready
        self._wait_for_ready()

        # VNC is served over a WebSocket on the proxy, not as a port preview:
        # wss://{proxyHost}/vnc/{sandboxId}?daytona_token={token}
        self.vnc_url = self._get_vnc_url()
        print(f"VNC WebSocket URL: {self.vnc_url}")

        self._vnc_server = None
        self.vnc_viewer_url = None
        if auto_open_vnc:
            self._open_vnc_viewer()

    def _wait_for_ready(self, timeout: int = 60) -> None:
        """Poll until desktop is ready."""
        start = time.time()
        while time.time() - start < timeout:
            status = self.sandbox.computer_use.status()
            if status.desktop == "ready":
                return
            if status.desktop == "failed":
                raise RuntimeError(
                    f"Desktop failed to start: {status.cause.code}: {status.cause.message}"
                )
            time.sleep(1)
        raise TimeoutError("Desktop did not become ready in time")

    def _get_vnc_url(self) -> str:
        """Build the proxied VNC WebSocket URL for this sandbox."""
        toolbox_url = getattr(self.sandbox._impl, "_toolbox_proxy_url", None)
        if not toolbox_url:
            raise RuntimeError("Could not determine the sandbox toolbox proxy URL")
        proxy_host = urlsplit(toolbox_url).netloc
        return (
            f"wss://{proxy_host}/vnc/{self.sandbox.id}"
            f"?daytona_token={quote(api_key, safe='')}"
        )

    def _open_vnc_viewer(self) -> None:
        """Serve a minimal noVNC page locally and open it in the browser."""
        ws_url = json.dumps(self.vnc_url)
        html = f"""<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>Daytona VNC</title>
  <style>
    html, body, #screen {{ margin: 0; padding: 0; height: 100%; background: #000; overflow: hidden; }}
    #status {{ position: fixed; left: 8px; bottom: 8px; color: #ddd; font: 12px sans-serif; }}
  </style>
</head>
<body>
  <div id="screen"></div>
  <div id="status">connecting...</div>
  <script type="module">
    import RFB from "https://cdn.jsdelivr.net/npm/@novnc/novnc@1.7.0/core/rfb.js";
    const status = document.getElementById("status");
    const rfb = new RFB(document.getElementById("screen"), {ws_url});
    rfb.scaleViewport = true;
    rfb.addEventListener("connect", () => {{ status.textContent = "connected"; }});
    rfb.addEventListener("disconnect", (e) => {{ status.textContent = "disconnected" + (e.detail.clean ? "" : " (error)"); }});
    rfb.addEventListener("securityfailure", (e) => {{ status.textContent = "security failure: " + e.detail.reason; }});
  </script>
</body>
</html>
"""
        data = html.encode("utf-8")

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, *args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._vnc_server = server
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.vnc_viewer_url = f"http://127.0.0.1:{server.server_address[1]}/"
        print(f"VNC viewer URL: {self.vnc_viewer_url}")
        webbrowser.open(self.vnc_viewer_url)
        print("Opened VNC viewer in browser")

    def screenshot(self):
        screenshot = self.sandbox.computer_use.screen.screenshot()
        return screenshot.screenshot

    def click(self, x: int, y: int, button: ComputerUseMouseButton = "left") -> str:
        self.sandbox.computer_use.mouse.click(x=x, y=y, button=button)
        return f"Clicked at position x: {x}, y: {y}"

    def click_element(self, name: str):
        node = self.sandbox.computer_use.a11y.find(
            scope="focused", name=name, role="button"
        ).matches[0]
        self.sandbox.computer_use.a11y.invoke(id=node.id)
        return f"Clicked on element with {name}"

    def scroll(
        self, x: int, y: int, direction: ComputerUseScrollDirection = "down"
    ) -> str:
        result = self.sandbox.computer_use.mouse.scroll(x=x, y=y, direction=direction)
        return f"Scrolled {direction}: {result.success}"

    def type(self, text: str):
        self.sandbox.computer_use.keyboard.type(text=text)
        return f"Typed: {text}"

    def press(self, key: str):
        self.sandbox.computer_use.keyboard.key(key=key)
        return f"Pressed key: {key}"

    def press_hot_key(self, key: str):
        # `keys` is a `+`-delimited chord, e.g. "ctrl+l" (not a single key name).
        self.sandbox.computer_use.keyboard.hotkey(keys=key)
        return f"Pressed hotkey: {key}"

    def release_hot_key(self, key: str):
        self.sandbox.computer_use.keyboard.up(key=key)
        return f"Released hotkey: {key}"

    def close(self):
        if self._vnc_server is not None:
            self._vnc_server.shutdown()
            self._vnc_server = None
        self.sandbox.computer_use.stop()
        return "Closed computer use"
