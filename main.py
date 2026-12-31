import sys
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from agent import computer_use_agent, computer_use

load_dotenv()


def main():
    try:
        response = computer_use_agent.invoke(
            {
                "messages": [
                    HumanMessage(
                        content="open the browser and navigate to https://github.com/prajwal-pl and take a screenshot"
                    )
                ]
            }
        )
        messages = response.get("messages", [])
        if messages:
            last_message = messages[-1]
            print(getattr(last_message, "text", None) or last_message.content)
    except Exception as e:
        print(f"\nAgent error: {e}", file=sys.stderr)
    finally:
        # Keep VNC open for inspection after task completes
        try:
            input("\nPress Enter to close VNC and stop computer use...")
        except EOFError:
            pass
        computer_use.close()


if __name__ == "__main__":
    main()
