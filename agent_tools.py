from langchain.tools import BaseTool
from computer_use import DaytonaComputerUse
from daytona.v2 import ComputerUseScrollDirection


class ComputerTool(BaseTool):
    computer: DaytonaComputerUse
    # Return tool errors (e.g. bad key names) to the model so it can recover
    # instead of aborting the whole agent run.
    handle_tool_error: bool = True


class ScreenShotTool(ComputerTool):
    name: str = "screenshot"
    description: str = "A tool for capturing screenshots inside a computer"

    def _run(self):
        b64 = self.computer.screenshot()
        return [
            {"type": "text", "text": "Screenshot captured."},
            {
                "type": "image_url",
                "image_url": {"url": f"data:image/png;base64,{b64}"},
            },
        ]


class ClickTool(ComputerTool):
    name: str = "click"
    description: str = "A tool for clicking on positions inside a computer"

    def _run(self, x: int, y: int):
        return self.computer.click(x, y)


class ClickElementTool(ComputerTool):
    name: str = "click_element"
    description: str = "A tool for clicking on elements inside a computer"

    def _run(self, name: str):
        return self.computer.click_element(name)


class ScrollTool(ComputerTool):
    name: str = "scroll"
    description: str = "A tool for scrolling inside a computer"

    def _run(self, x: int, y: int, direction: ComputerUseScrollDirection):
        return self.computer.scroll(x, y, direction)


class TypeTool(ComputerTool):
    name: str = "type_text"
    description: str = "A tool for typing inside a computer"

    def _run(self, text: str):
        return self.computer.type(text)


class PressTool(ComputerTool):
    name: str = "press"
    description: str = (
        "A tool for pressing a single key inside a computer. "
        "Use single key names such as 'enter', 'escape', 'tab', 'backspace', "
        "'up', 'down', 'left', 'right', or a single character. "
        "For key combinations like ctrl+l use the hotkey tool instead."
    )

    def _run(self, key: str):
        return self.computer.press(key)


class HotKeyTool(ComputerTool):
    name: str = "hotkey"
    description: str = (
        "A tool for pressing a key combination (chord) inside a computer, "
        "for example 'ctrl+l', 'ctrl+c', 'alt+f4' or 'ctrl+shift+t'."
    )

    def _run(self, key: str):
        return self.computer.press_hot_key(key)
