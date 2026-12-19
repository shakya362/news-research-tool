"""Load application settings from the repository-root .env file."""
import os
from pathlib import Path
from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(REPO_ROOT / ".env")


def load_settings():
    return {
        "groq_api_key": os.getenv("GROQ_API_KEY", "").strip(),
        "news_api_key": os.getenv("NEWS_API_KEY", "").strip(),
        "groq_model": os.getenv("GROQ_MODEL", "openai/gpt-oss-120b").strip(),
    }
