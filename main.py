import os
from dotenv import load_dotenv
from daytona import Daytona, DaytonaConfig
from config import daytona_config

load_dotenv()

# api_key = os.getenv("DAYTONA_API_KEY")

# if not api_key:
#     raise ValueError("DAYTONA_API_KEY is not set in the environment variables.")


# daytona = Daytona(config=daytona_config)

# sandbox = daytona.v2.create()

# sandbox.computer_use.start()
# if __name__ == "__main__":
