import re
from typing import Iterable


AREA_PATTERNS = [
    re.compile(r"\bVV\s*Mohalla\b", re.IGNORECASE),
    re.compile(r"\bVijayanagar\s*(1st|First)\s*Stage\b", re.IGNORECASE),
    re.compile(r"\bVijayanagar\s*(2nd|Second)\s*Stage\b", re.IGNORECASE),
    re.compile(r"\bJayalakshmipuram\b", re.IGNORECASE),
    re.compile(r"\bKalidasa\s*Road\b", re.IGNORECASE),
    re.compile(r"\bGokulam\b", re.IGNORECASE),
]

POWER_PATTERNS = [
    re.compile(r"\bpower\s*cut\b", re.IGNORECASE),
    re.compile(r"\bpower\s*outage\b", re.IGNORECASE),
    re.compile(r"\belectricity\s*outage\b", re.IGNORECASE),
    re.compile(r"\bpower\s*failure\b", re.IGNORECASE),
    re.compile(r"\bload\s*shedding\b", re.IGNORECASE),
    re.compile(r"\bpower\s*shutdown\b", re.IGNORECASE),
    re.compile(r"\bpower\s*interruption\b", re.IGNORECASE),
]

MYSORE_PATTERNS = [
    re.compile(r"\bMysore\b", re.IGNORECASE),
    re.compile(r"\bMysuru\b", re.IGNORECASE),
]


def matches_any(text: str, patterns: Iterable[re.Pattern]) -> bool:
    return any(p.search(text) for p in patterns)


def is_candidate(text: str) -> bool:
    if not matches_any(text, POWER_PATTERNS):
        return False
    if matches_any(text, AREA_PATTERNS):
        return True
    return matches_any(text, MYSORE_PATTERNS)


