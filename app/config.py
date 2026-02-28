import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
DATABASE_URL: str = "sqlite:///./verimind.db"
APP_TITLE: str = "VeriMind AI"
APP_VERSION: str = "1.0.0"
