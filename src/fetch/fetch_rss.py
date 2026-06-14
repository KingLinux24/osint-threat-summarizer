import os
import time
import yaml
import feedparser
from pathlib import Path
from typing import Any, Dict, List

OUT = Path("data/raw/items.jsonl")
OUT.parent.mkdir(parents=True, exist_ok=True)

def load_config() -> Dict[str, Any]:
    return yaml.safe_load(Path("feeds.yaml").read_text(encoding="utf-8"))

def normalize_entry(feed_name: str, entry: Any) -> Dict[str, Any]:
    return {
        "feed": feed_name,
        "title": entry.get("title", ""),
        "link": entry.get("link", ""),
        "published": entry.get("published", "") or entry.get("updated", ""),
        "summary": entry.get("summary", "") or entry.get("description", "")
    }

def main():
    cfg = load_config()
    user_agent = os.getenv("USER_AGENT", "osint-threat-summarizer/1.0")
    items: List[Dict[str, Any]] = []

    for f in cfg.get("feeds", []):
        parsed = feedparser.parse(f["url"], agent=user_agent)
        for entry in parsed.entries[:50]:
            items.append(normalize_entry(f["name"], entry))
        time.sleep(0.2)

    # write JSONL
    with OUT.open("w", encoding="utf-8") as fp:
        import json
        for it in items:
            fp.write(json.dumps(it) + "\n")

if __name__ == "__main__":
    main()
