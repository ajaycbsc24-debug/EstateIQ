import os
from pathlib import Path
from dotenv import load_dotenv

# Locate and load the backend .env file
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=ENV_FILE)

# EstateIQ configuration
PROJECT_NAME = os.getenv("PROJECT_NAME", "EstateIQ")
PROJECT_VERSION = os.getenv("PROJECT_VERSION", "1.0.0")
DEBUG = os.getenv("DEBUG", "False").lower() == "true"
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./estateiq.db")