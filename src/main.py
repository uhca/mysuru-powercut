import os
from typing import List

from .config import AREAS, GROK_API_KEY, GROK_MODEL
from .filters import AREA_PATTERNS, POWER_PATTERNS, matches_any
from .grok import classify_with_grok
from .models import Article
from .sources import fetch_all_sources
from .state import load_seen, save_seen
from .telegram import send_message


def extract_areas(text: str) -> List[str]:
    matched = []
    for area, pattern in zip(AREAS, AREA_PATTERNS):
        if pattern.search(text):
            matched.append(area)
    return matched


def rule_based_relevance(article: Article):
    text = f"{article.title}\n{article.content}"
    if not matches_any(text, POWER_PATTERNS):
        return False, []
    areas = extract_areas(text)
    if not areas:
        return False, []
    return True, areas


def grok_relevance(article: Article):
    text = f"{article.title}\n{article.content}"
    result = classify_with_grok(text)
    relevant = bool(result.get("relevant"))
    areas = [a for a in result.get("areas", []) if isinstance(a, str)]
    if relevant and not areas:
        areas = extract_areas(text)
    return relevant, areas, result.get("reason", "")


def format_summary(items: List[Article], areas_map: dict) -> str:
    lines = ["Power cut alerts in Mysore areas:", ""]
    for item in items:
        areas = ", ".join(areas_map.get(item.id, [])) or "(area not parsed)"
        lines.append(f"- {item.title}")
        lines.append(f"  Source: {item.source}")
        lines.append(f"  Areas: {areas}")
        lines.append(f"  Link: {item.url}")
        lines.append("")
    return "\n".join(lines).strip()


def main():
    print("Fetching sources...")
    articles = fetch_all_sources()
    print(f"Fetched {len(articles)} items")

    seen = load_seen()
    new_items = [a for a in articles if a.id not in seen]
    print(f"New items: {len(new_items)}")

    relevant_items: List[Article] = []
    areas_map = {}

    use_grok = bool(GROK_API_KEY and GROK_MODEL)
    for article in new_items:
        if use_grok:
            relevant, areas, reason = grok_relevance(article)
            if not relevant:
                continue
        else:
            relevant, areas = rule_based_relevance(article)
            if not relevant:
                continue
            reason = "rule-based"

        if not areas:
            continue

        relevant_items.append(article)
        areas_map[article.id] = areas
        print(f"Relevant: {article.title} ({reason})")

    if relevant_items:
        message = format_summary(relevant_items, areas_map)
        send_message(message)
        print("Alert sent")
    else:
        print("No relevant items")

    # Mark everything seen to avoid repeat spam
    for article in new_items:
        seen.add(article.id)
    save_seen(seen)


if __name__ == "__main__":
    main()

