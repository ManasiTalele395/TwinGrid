
import os
from pathlib import Path

from dotenv import load_dotenv


# backend/.env
BACKEND_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BACKEND_DIR / ".env")


def get_timeout():
    """Read and safely constrain the AI timeout."""

    value = float(
        os.getenv("AI_TIMEOUT_SECONDS", "6")
    )

    return max(1.0, min(6.0, value))


class Settings:

    APP_NAME = "TwinGrid"

    APP_VERSION = "0.2.0"

    AI_PROVIDER = os.getenv(
        "AI_PROVIDER",
        "rule_based"
    ).lower()

    AI_MODEL = os.getenv(
        "AI_MODEL",
        "gemini-2.5-flash"
    )

    GEMINI_API_KEY = os.getenv(
        "GEMINI_API_KEY",
        ""
    )

    NVIDIA_API_KEY = os.getenv(
        "NVIDIA_API_KEY",
        ""
    )

    AI_TIMEOUT_SECONDS = get_timeout()


settings = Settings()
