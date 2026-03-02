from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Article:
    id: str
    title: str
    url: str
    source: str
    published_at: Optional[datetime]
    content: str
