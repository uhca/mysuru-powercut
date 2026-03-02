import json
import requests
from typing import Dict, Any

from .config import AREAS, GROK_API_KEY, GROK_BASE_URL, GROK_MODEL

SYSTEM_PROMPT = (
    "You are classifying news posts about power cuts in Mysore. "
    "Return JSON only."
)

USER_PROMPT_TEMPLATE = (
    "Determine whether the following text is about a power cut affecting any of these areas: "
    "{areas}. If relevant, list the matching areas. "
    "Return JSON: {\"relevant\": true|false, \"areas\": [..], \"reason\": \"...\"}.\n\n"
    "Text:\n{content}"
)


def _post_json(url: str, payload: Dict[str, Any], headers: Dict[str, str]) -> Dict[str, Any]:
    resp = requests.post(url, json=payload, headers=headers, timeout=30)
    resp.raise_for_status()
    return resp.json()


def classify_with_grok(content: str) -> Dict[str, Any]:
    if not GROK_API_KEY or not GROK_MODEL:
        return {"relevant": False, "areas": [], "reason": "Grok not configured"}

    url = f"{GROK_BASE_URL}/chat/completions"
    headers = {
        "Authorization": f"Bearer {GROK_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": GROK_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": USER_PROMPT_TEMPLATE.format(areas=", ".join(AREAS), content=content),
            },
        ],
        "temperature": 0,
    }

    data = _post_json(url, payload, headers)
    message = data.get("choices", [{}])[0].get("message", {}).get("content", "")
    try:
        return json.loads(message)
    except Exception:
        return {"relevant": False, "areas": [], "reason": "Invalid JSON from Grok"}

