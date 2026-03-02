import os


AREAS = [
    "VV Mohalla",
    "Vijayanagar 1st Stage",
    "Vijayanagar 2nd Stage",
    "Jayalakshmipuram",
    "Kalidasa Road",
    "Gokulam",
]

# Power-cut keyword hints
KEYWORDS = [
    "power cut",
    "power outage",
    "power failure",
    "electricity outage",
    "load shedding",
    "scheduled power",
    "power shutdown",
]

# Telegram
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()

# Grok (xAI)
GROK_API_KEY = os.getenv("GROK_API_KEY", "").strip()
GROK_BASE_URL = os.getenv("GROK_BASE_URL", "https://api.x.ai/v1").strip()
GROK_MODEL = os.getenv("GROK_MODEL", "").strip()

# X (optional)
X_BEARER_TOKEN = os.getenv("X_BEARER_TOKEN", "").strip()
X_HANDLES = [h.strip().lstrip("@").lower() for h in os.getenv("X_HANDLES", "").split(",") if h.strip()]

# Behavior
MAX_ARTICLES_PER_SOURCE = int(os.getenv("MAX_ARTICLES_PER_SOURCE", "50"))

