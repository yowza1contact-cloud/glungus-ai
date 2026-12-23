
from pathlib import Path

# Main application configuration

APP_NAME = "GLUNGUS AI"
VERSION = "0.2.0"

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

MEMORY_FILE = DATA_DIR / "memories.json"
CONVERSATION_FILE = DATA_DIR / "conversations.json"
PREFERENCES_FILE = DATA_DIR / "preferences.json"

ENV_FILE = BASE_DIR / ".env"

DEFAULT_PERSONALITY = "Friendly, humorous and helpful"

DEFAULT_PREFERENCES = {
    "personality": DEFAULT_PERSONALITY,
    "instructions": "",
    "response_style": "Balanced",
    "response_length": "Medium",
    "provider": "Not configured",
    "model": "Not configured"
}


def initialize():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
