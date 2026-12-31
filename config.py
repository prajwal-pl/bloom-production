from daytona import DaytonaConfig
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("DAYTONA_API_KEY")

daytona_config = DaytonaConfig(api_key=api_key)
