import json
from pathlib import Path
from src.extract.iocs import extract_iocs

INP = Path("data/processed/items_clustered.jsonl")
OUT = Path("data/processed/items_enriched.jsonl")
OUT.parent.mkdir(parents=True, exist_ok=True)

def main():
    with INP.open("r", encoding="utf-8") as fp_in, OUT.open("w", encoding="utf-8") as fp_out:
        for line in fp_in:
            it = json.loads(line)
            text = (it.get("title", "") + " " + it.get("summary", ""))
            it["iocs"] = extract_iocs(text)
            fp_out.write(json.dumps(it) + "\n")

if __name__ == "__main__":
    main()
