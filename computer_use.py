from dotenv import load_dotenv
from config import daytona_config
from daytona import Daytona
from daytona.v2 import ComputerUseMouseButton, ComputerUseScrollDirection

load_dotenv()


class DaytonaComputerUse:
    def __init__(self, sandbox_id: str | None = None) -> None:
        self.daytona = Daytona(config=daytona_config)
        if sandbox_id:
            self.sandbox = self.daytona.v2.get(sandbox_id)
        else:
            self.sandbox = self.daytona.v2.create()
        self.sandbox.computer_use.start()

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
