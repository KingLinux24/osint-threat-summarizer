import json
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

INP = Path("data/raw/items.jsonl")
OUT = Path("data/processed/items_deduped.jsonl")
OUT.parent.mkdir(parents=True, exist_ok=True)

def norm_text(s: str) -> str:
    s = s.lower().strip()
    s = re.sub(r"\s+", " ", s)
    return s

def main():
    seen: set[Tuple[str, str]] = set()
    out: List[Dict[str, Any]] = []

    with INP.open("r", encoding="utf-8") as fp:
        for line in fp:
            it = json.loads(line)
            key = (norm_text(it.get("title", "")), norm_text(it.get("link", "")))
            if key in seen:
                continue
            seen.add(key)
            out.append(it)

    with OUT.open("w", encoding="utf-8") as fp:
        for it in out:
            fp.write(json.dumps(it) + "\n")

if __name__ == "__main__":
    main()
