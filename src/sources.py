import hashlib
import json
from datetime import datetime
from typing import List
from urllib.parse import quote

import feedparser
import requests
from dateutil import parser as dateparser

from .config import MAX_ARTICLES_PER_SOURCE, X_BEARER_TOKEN, X_HANDLES
from .models import Article

USER_AGENT = "mysore-powercut-bot/1.0"


def _hash_id(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _parse_date(value: str):
    if not value:
        return None
    try:
        return dateparser.parse(value)
    except Exception:
        return None


def fetch_google_news(query: str, source: str) -> List[Article]:
    q = quote(query)
    url = f"https://news.google.com/rss/search?q={q}&hl=en-IN&gl=IN&ceid=IN:en"
    feed = feedparser.parse(url)
    articles: List[Article] = []
    for entry in feed.entries[:MAX_ARTICLES_PER_SOURCE]:
        title = entry.get("title", "").strip()
        link = entry.get("link", "").strip()
        published = _parse_date(entry.get("published", ""))
        summary = entry.get("summary", "").strip()
        content = f"{title}\n{summary}".strip()
        if not (title and link):
            continue
        articles.append(
            Article(
                id=_hash_id(link),
                title=title,
                url=link,
                source=source,
                published_at=published,
                content=content,
            )
        )
    return articles


def fetch_star_of_mysore() -> List[Article]:
    query = "site:starofmysore.com (power cut OR power outage OR electricity) Mysore"
    return fetch_google_news(query, "Star of Mysore (via Google News)")


def fetch_other_media() -> List[Article]:
    query = "Mysore power cut OR Mysuru power outage OR electricity outage Mysore"
    return fetch_google_news(query, "Other media (via Google News)")


def fetch_reddit_mysore() -> List[Article]:
    url = f"https://www.reddit.com/r/mysore/new.json?limit={MAX_ARTICLES_PER_SOURCE}"
    headers = {"User-Agent": USER_AGENT}
    resp = requests.get(url, headers=headers, timeout=20)
    resp.raise_for_status()
    data = resp.json()
    articles: List[Article] = []
    for child in data.get("data", {}).get("children", []):
        post = child.get("data", {})
        title = post.get("title", "").strip()
        link = post.get("url", "").strip()
        created = post.get("created_utc")
        published = datetime.utcfromtimestamp(created) if created else None
        selftext = post.get("selftext", "").strip()
        content = f"{title}\n{selftext}".strip()
        if not (title and link):
            continue
        articles.append(
            Article(
                id=_hash_id(f"reddit:{post.get('id', link)}"),
                title=title,
                url=link,
                source="reddit.com/r/mysore",
                published_at=published,
                content=content,
            )
        )
    return articles


def fetch_x_journalists() -> List[Article]:
    if not X_BEARER_TOKEN or not X_HANDLES:
        return []

    handle_query = " OR ".join([f"from:{h}" for h in X_HANDLES])
    keyword_query = "(power cut OR power outage OR electricity OR load shedding)"
    location_query = "(Mysore OR Mysuru)"
    query = f"({handle_query}) {keyword_query} {location_query}"

    url = "https://api.x.com/2/tweets/search/recent"
    headers = {
        "Authorization": f"Bearer {X_BEARER_TOKEN}",
        "User-Agent": USER_AGENT,
    }
    params = {
        "query": query,
        "max_results": "20",
        "tweet.fields": "created_at,author_id",
    }
    resp = requests.get(url, headers=headers, params=params, timeout=20)
    if resp.status_code == 403:
        return []
    resp.raise_for_status()
    data = resp.json()

    articles: List[Article] = []
    for item in data.get("data", [])[:MAX_ARTICLES_PER_SOURCE]:
        text = item.get("text", "").strip()
        tweet_id = item.get("id", "")
        created_at = _parse_date(item.get("created_at", ""))
        if not (text and tweet_id):
            continue
        url = f"https://x.com/i/web/status/{tweet_id}"
        articles.append(
            Article(
                id=_hash_id(f"x:{tweet_id}"),
                title=text[:80] + ("..." if len(text) > 80 else ""),
                url=url,
                source="X (journalists)",
                published_at=created_at,
                content=text,
            )
        )
    return articles


def fetch_all_sources() -> List[Article]:
    articles: List[Article] = []
    for fn in [fetch_star_of_mysore, fetch_other_media, fetch_reddit_mysore, fetch_x_journalists]:
        try:
            articles.extend(fn())
        except Exception:
            continue
    return articles

