from langchain.tools import BaseTool
from computer_use import DaytonaComputerUse
from daytona.v2 import ComputerUseScrollDirection


class ScreenShotTool(BaseTool):
    name: str = "Screenshot Tool"
    description: str = "A tool for capturing screenshots inside a computer"
    computer: DaytonaComputerUse

    def _run(self):
        return self.computer.screenshot()


class ClickTool(BaseTool):
    name: str = "Click Tool"
    description: str = "A tool for clicking on positions inside a computer"
    computer: DaytonaComputerUse

    def _run(self, x: int, y: int):
        return self.computer.click(x, y)


class ClickElementTool(BaseTool):
    name: str = "Click Element Tool"
    description: str = "A tool for clicking on elements inside a computer"
    computer: DaytonaComputerUse

    def _run(self, name: str):
        return self.computer.click_element(name)


class ScrollTool(BaseTool):
    name: str = "Scroll Tool"
    description: str = "A tool for scrolling inside a computer"
    computer: DaytonaComputerUse

    def _run(self, x: int, y: int, direction: ComputerUseScrollDirection):
        return self.computer.scroll(x, y, direction)


class TypeTool(BaseTool):
    name: str = "Type Tool"
    description: str = "A tool for typing inside a computer"
    computer: DaytonaComputerUse

    def _run(self, text: str):
        return self.computer.type(text)


class PressTool(BaseTool):
    name: str = "Press Tool"
    description: str = "A tool for pressing keys inside a computer"
    computer: DaytonaComputerUse

    def _run(self, key: str):
        return self.computer.press(key)


class HotKeyTool(BaseTool):
    name: str = "HotKey Tool"
    description: str = "A tool for pressing hotkeys inside a computer"
    computer: DaytonaComputerUse

    def _run_press_hotkey(self, key: str):
        return self.computer.press_hot_key(key)

    def _run_release_hotkey(self, key: str):
        return self.computer.release_hot_key(key)
