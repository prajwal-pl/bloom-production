from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import HumanMessage, ToolMessage
from agent_tools import (
    ScreenShotTool,
    ClickTool,
    ClickElementTool,
    ScrollTool,
    TypeTool,
    PressTool,
    HotKeyTool,
)
from computer_use import DaytonaComputerUse

load_dotenv()

computer_use = DaytonaComputerUse(auto_open_vnc=True)

tools = [
    ScreenShotTool(computer=computer_use),
    ClickTool(computer=computer_use),
    ClickElementTool(computer=computer_use),
    ScrollTool(computer=computer_use),
    TypeTool(computer=computer_use),
    PressTool(computer=computer_use),
    HotKeyTool(computer=computer_use),
]


class ScreenshotToUserMessageMiddleware(AgentMiddleware):
    """Attach screenshot images as a user message.

    DeepSeek's API only accepts image input in user messages (and
    langchain-deepseek serializes list content in tool messages as JSON text).
    Strip images out of screenshot ToolMessages and attach the latest one as a
    trailing user message before each model call.
    """

    def wrap_model_call(self, request, handler):
        messages = list(request.messages)

        # Tool results for the current step are at the end of the message list.
        trailing_start = len(messages)
        while trailing_start > 0 and isinstance(messages[trailing_start - 1], ToolMessage):
            trailing_start -= 1

        changed = False
        latest_image = None
        processed = []

        for idx, msg in enumerate(messages):
            if isinstance(msg, ToolMessage) and isinstance(msg.content, list):
                text_blocks = []
                image_blocks = []
                for block in msg.content:
                    if isinstance(block, dict) and block.get("type") in ("image_url", "image"):
                        image_blocks.append(block)
                    else:
                        text_blocks.append(block)
                if image_blocks:
                    if idx >= trailing_start:
                        latest_image = image_blocks[-1]
                    processed.append(
                        msg.model_copy(
                            update={"content": text_blocks or "Screenshot captured."}
                        )
                    )
                    changed = True
                    continue
            processed.append(msg)

        if latest_image is not None:
            processed.append(
                HumanMessage(
                    content=[
                        {"type": "text", "text": "Current screenshot of the desktop:"},
                        latest_image,
                    ]
                )
            )
            changed = True

        if changed:
            request = request.override(messages=processed)
        return handler(request)


computer_use_agent = create_agent(
    tools=tools,
    # DeepSeek V4.1 Flash (deepseek-flash) — natively multimodal, accepts image input.
    model="deepseek:deepseek-flash",
    middleware=[ScreenshotToUserMessageMiddleware()],
    name="Computer Use Agent",
    system_prompt=(
        "You are an agent designed to autonomously use a computer with the provided tools. "
        "Your job is to perform the task given to you, and you can only use the tools provided to you. "
        "Do not make assumptions about the state of the computer or the environment. "
        "If you need to make assumptions, ask the user for clarification. "
        "If you encounter an error, try to recover from it. "
        "If you are unable to complete the task, ask the user for help."
    ),
)
