from fastapi import FastAPI
from pathlib import Path
import json

BRIEF = Path("data/processed/daily_brief.json")

app = FastAPI(title="OSINT Threat Summarizer", version="1.0")

@app.get("/brief")
def brief():
    if not BRIEF.exists():
        return {"error": "Run pipeline first: python src/reporting/build_brief.py"}
    return json.loads(BRIEF.read_text(encoding="utf-8"))
