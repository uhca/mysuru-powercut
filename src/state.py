import json
from pathlib import Path
from typing import Set


STATE_PATH = Path(__file__).resolve().parent.parent / "data" / "seen.json"


def load_seen() -> Set[str]:
    if not STATE_PATH.exists():
        return set()
    try:
        data = json.loads(STATE_PATH.read_text())
    except Exception:
        return set()
    if isinstance(data, dict):
        return set(data.keys())
    if isinstance(data, list):
        return set(data)
    return set()


def save_seen(seen: Set[str]) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    data = {k: True for k in seen}
    STATE_PATH.write_text(json.dumps(data, indent=2, sort_keys=True))

