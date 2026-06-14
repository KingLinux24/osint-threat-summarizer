# 🛡️ OSINT Threat Intelligence Summarizer

> A lightweight, automated pipeline that pulls threat intelligence from public OSINT sources — RSS feeds and advisory pages — and produces a structured **daily analyst briefing** with clustered themes, IOC extraction, and an optional LLM-enhanced summary layer.

**Author:** Israel Mbiyavanga David  
**Stack:** Python · FastAPI · scikit-learn · feedparser · BeautifulSoup  
**Mode:** Deterministic (no LLM required) · Optional LLM mode (provider-agnostic)

---

## 📌 Table of Contents

1. [What is Threat Intel Summarization?](#1-what-is-threat-intel-summarization)
2. [Architecture Overview](#2-architecture-overview)
3. [Project Structure](#3-project-structure)
4. [Getting Started](#4-getting-started)
5. [Feed Configuration](#5-feed-configuration)
6. [Pipeline — Step by Step](#6-pipeline--step-by-step)
7. [IOC Extraction Patterns & Limitations](#7-ioc-extraction-patterns--limitations)
8. [Optional LLM Mode](#8-optional-llm-mode)
9. [REST API](#9-rest-api)
10. [Example Daily Brief Output](#10-example-daily-brief-output)
11. [Live Demo — API Screenshots](#11-live-demo--api-screenshots)
12. [Ethics & Compliance](#12-ethics--compliance)
13. [Future Improvements](#13-future-improvements)

---

## 1. What is Threat Intel Summarization?

Security Operations Centers (SOCs) face an overwhelming volume of alerts, CVE disclosures, and threat reports every single day — from dozens of different sources simultaneously.

**Threat Intelligence Summarization** automates this process by:

- Ingesting raw data from public OSINT feeds (CISA, NVD, SANS ISC)
- Deduplicating near-identical articles across sources
- Clustering related incidents into thematic groups (e.g., "Microsoft Patch Tuesday", "Supply Chain Attacks")
- Extracting actionable Indicators of Compromise (IOCs) — IPs, domains, hashes, CVE IDs
- Producing a concise daily brief so analysts spend less time reading and more time hunting

Without this kind of automation, a SOC analyst might spend 2–3 hours per day just reading news feeds. This pipeline condenses that into a structured, machine-readable report generated in seconds.

---

## 2. Architecture Overview

```
Public OSINT Feeds (RSS/Atom)
        │
        ▼
┌─────────────────┐
│  fetch_rss.py   │  ← Pulls up to 50 entries per feed
└────────┬────────┘
         │  data/raw/items.jsonl
         ▼
┌─────────────────┐
│   dedupe.py     │  ← Normalizes titles + links, removes duplicates
└────────┬────────┘
         │  data/processed/items_deduped.jsonl
         ▼
┌─────────────────┐
│   cluster.py    │  ← TF-IDF + KMeans grouping by topic
└────────┬────────┘
         │  data/processed/items_clustered.jsonl
         ▼
┌─────────────────┐
│ enrich_items.py │  ← Regex IOC extraction (IPs, domains, hashes, CVEs)
└────────┬────────┘
         │  data/processed/items_enriched.jsonl
         ▼
┌─────────────────┐
│ build_brief.py  │  ← Deterministic summary + optional LLM layer
└────────┬────────┘
         │  data/processed/daily_brief.json
         │  docs/examples/daily_brief.md
         ▼
┌─────────────────┐
│  FastAPI /brief │  ← REST API serving the structured brief
└─────────────────┘
```

---

## 3. Project Structure

```
osint-threat-summarizer/
├── feeds.yaml                    # Editable OSINT feed list
├── .env.example                  # LLM config template
├── requirements.txt
├── README.md
├── data/
│   ├── raw/
│   │   └── items.jsonl           # Raw feed entries
│   └── processed/
│       ├── items_deduped.jsonl
│       ├── items_clustered.jsonl
│       ├── items_enriched.jsonl
│       └── daily_brief.json      # Final machine-readable brief
├── docs/
│   └── examples/
│       └── daily_brief.md        # Final human-readable brief
├── src/
│   ├── fetch/
│   │   └── fetch_rss.py
│   ├── dedupe/
│   │   └── dedupe.py
│   ├── cluster/
│   │   └── cluster.py
│   ├── extract/
│   │   ├── iocs.py
│   │   └── enrich_items.py
│   ├── summarize/
│   │   └── deterministic.py
│   ├── reporting/
│   │   └── build_brief.py
│   ├── llm/
│   │   ├── client.py
│   │   └── prompts.py
│   ├── api/
│   │   └── app.py
│   ├── models/                   # Saved TF-IDF + KMeans models
│   └── utils/
└── tests/
```

---

## 4. Getting Started

### Prerequisites

- Python 3.10+
- Git

### Installation

```bash
# Clone the repository
git clone https://github.com/<your-username>/osint-threat-summarizer.git
cd osint-threat-summarizer

# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate        # Linux/macOS
# .venv\Scripts\activate         # Windows

# Install dependencies
pip install -U pip
pip install requests feedparser pyyaml beautifulsoup4 lxml
pip install pandas numpy scikit-learn joblib
pip install python-dateutil
pip install fastapi uvicorn
pip freeze > requirements.txt
```

### Environment Setup

```bash
cp .env.example .env
# Edit .env only if you want to enable LLM mode (optional)
```

`.env.example`:
```
LLM_PROVIDER=none
LLM_API_KEY=
LLM_MODEL=
USER_AGENT=osint-threat-summarizer/1.0
```

---

## 5. Feed Configuration

All OSINT sources are managed in a single editable file: `feeds.yaml`.  
No code changes are needed to add, remove, or swap feeds.

```yaml
feeds:
  - name: "CISA Alerts"
    type: "rss"
    url: "https://www.cisa.gov/uscert/ncas/alerts.xml"

  - name: "CISA Current Activity"
    type: "rss"
    url: "https://www.cisa.gov/uscert/ncas/current-activity.xml"

  - name: "NVD CVE Feed (recent)"
    type: "rss"
    url: "https://nvd.nist.gov/feeds/xml/cve/misc/nvd-rss.xml"

  - name: "SANS Internet Storm Center"
    type: "rss"
    url: "https://isc.sans.edu/rssfeed.xml"
```

To add a new source, simply append a new block with `name`, `type`, and `url`. The pipeline will pick it up automatically on the next run.

---

## 6. Pipeline — Step by Step

Run each stage in order from the project root directory. Always use `python -m` (not `python src/...`) to avoid Python import path errors.

### Step 1 — Fetch Articles

```bash
python -m src.fetch.fetch_rss
```

Pulls up to 50 entries per feed, normalizes fields (`title`, `link`, `published`, `summary`), and writes to `data/raw/items.jsonl`.

---

### Step 2 — Deduplicate

```bash
python -m src.dedupe.dedupe
```

Normalizes all titles and links to lowercase, strips whitespace, and discards exact duplicates. Output: `data/processed/items_deduped.jsonl`.

---

### Step 3 — Cluster by Topic

```bash
python -m src.cluster.cluster
```

Builds a TF-IDF matrix from article titles + summaries, then applies KMeans clustering. The number of clusters `k` is computed heuristically as `max(2, min(10, n // 6))`. Saves the fitted models to `src/models/` for reuse.

---

### Step 4 — Extract IOCs

```bash
python -m src.extract.enrich_items
```

Runs regex patterns over each article's text to extract IPs, domains, SHA-256/MD5 hashes, and CVE IDs. Attaches the results to each item as an `iocs` field.

---

### Step 5 — Build Daily Brief

```bash
python -m src.reporting.build_brief
```

Groups items by cluster, generates a deterministic summary per cluster (top titles, top IOCs, source links), and writes:

- `data/processed/daily_brief.json` — machine-readable
- `docs/examples/daily_brief.md` — human-readable Markdown

---

### Step 6 — Serve via API

```bash
uvicorn src.api.app:app --reload --port 8000
```

Opens the REST API at `http://127.0.0.1:8000/brief`  
Interactive docs (Swagger UI): `http://127.0.0.1:8000/docs`

---

## 7. IOC Extraction Patterns & Limitations

The `src/extract/iocs.py` module uses regular expressions to identify technical indicators within free text.

| IOC Type | Regex Pattern | Known Limitations |
|----------|--------------|-------------------|
| **IP Addresses** | `\b(?:\d{1,3}\.){3}\d{1,3}\b` | May flag software version strings (e.g. `10.0.28200.8457`) as IPs |
| **Domains** | `\b([a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}\b` | High false-positive rate; requires manual noisy-domain blocklist |
| **SHA-256 Hashes** | `\b[a-fA-F0-9]{64}\b` | Cannot confirm malicious intent — only presence in text |
| **MD5 Hashes** | `\b[a-fA-F0-9]{32}\b` | Overlaps with other hex strings; may produce false positives |
| **CVE IDs** | `\bCVE-\d{4}-\d{4,7}\b` | Extracts the ID only; does not indicate active exploitation |

**Important:** IOC extraction here is a signal, not a verdict. Always cross-reference extracted indicators against threat intel platforms (VirusTotal, OTX, Shodan) before acting on them.

---

## 8. Optional LLM Mode

By default the summarizer runs in **deterministic mode** — no AI API calls, no cost, works offline.

If you want richer natural language summaries and a "What to do next" checklist per cluster, you can enable **LLM mode**:

### Enable LLM Mode

1. Copy `.env.example` to `.env`
2. Set your provider and credentials:

```bash
LLM_PROVIDER=openai        # or: anthropic, local, ollama
LLM_API_KEY=sk-...
LLM_MODEL=gpt-4o
```

3. Implement the `generate_text()` function in `src/llm/client.py` for your chosen provider.

### Why Provider-Agnostic?

The LLM layer is intentionally decoupled from any vendor. The `client.py` module only exposes two functions — `llm_enabled()` and `generate_text(prompt)`. You can swap OpenAI for Anthropic Claude, a local Ollama model, or any other provider by changing only that file. The rest of the pipeline never needs to know which model is running.

### What the LLM Prompt Asks For

Each cluster prompt requests:

1. A short paragraph summarizing the threat theme
2. Why defenders should care
3. An action checklist (3–7 bullets)
4. Called-out CVEs and IOCs only where present

The prompt explicitly instructs the model **not to invent exploitation details** without evidence.

---

## 9. REST API

The FastAPI application in `src/api/app.py` exposes a single endpoint:

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/brief` | Returns the full daily brief as JSON |
| `GET` | `/docs` | Interactive Swagger UI |
| `GET` | `/openapi.json` | OpenAPI schema |

### Example Request

```bash
curl -X 'GET' \
  'http://127.0.0.1:8000/brief' \
  -H 'accept: application/json'
```

### Example Response Structure

```json
{
  "total_items": 10,
  "cluster_count": 2,
  "clusters": [
    {
      "cluster_id": 1,
      "summary": {
        "headline": "ISC Stormcast For Friday, June 12th, 2026",
        "item_count": 8,
        "top_titles": ["..."],
        "sources": ["https://isc.sans.edu/diary/rss/33074", "..."],
        "iocs": {
          "cves": [],
          "domains": ["isc.sans.edu"],
          "ips": []
        }
      }
    }
  ]
}
```

---

## 10. Example Daily Brief Output

```markdown
# Daily Threat Intelligence Brief

Total items: 10
Clusters: 2

## Cluster 1: ISC Stormcast For Friday, June 12th, 2026
Items: 8

Top sources:
- ISC Stormcast For Friday, June 12th, 2026 (https://isc.sans.edu/diary/rss/33074)
- Microsoft June 2026 Patch Tuesday (https://isc.sans.edu/diary/rss/33064)
- TeamPCP Supply Chain Campaign: Activity Through 2026-06-07 (https://isc.sans.edu/diary/rss/33060)

IOCs:
- CVEs: None found
- Domains: isc.sans.edu, microsoft.com
- IPs: None found

## Cluster 0: CISA Advisory — Critical Infrastructure
Items: 2

IOCs:
- CVEs: CVE-2026-12345
- Domains: malicious-infra.net
- IPs: 198.51.100.45
```

---

## 11. Live Demo — API Screenshots

### Swagger UI — GET /brief endpoint

<img width="1865" height="733" alt="Screenshot 2026-06-14 190914" src="https://github.com/user-attachments/assets/e91968fc-38a0-49c9-afb4-c1786282ef27" />


*FastAPI auto-generated interactive documentation at `http://127.0.0.1:8000/docs`. The `/brief` endpoint requires no parameters and returns the full daily brief.*

---

### Live API Response — Real OSINT Data (June 14, 2026)

<img width="1811" height="684" alt="Screenshot 2026-06-14 190930" src="https://github.com/user-attachments/assets/d39d50a2-9eeb-46cb-9a9b-9c479e821e23" />


*The API returned a `200 OK` response with `10 total_items` grouped into `2 clusters`. Real headlines from SANS ISC include the Microsoft June 2026 Patch Tuesday report and the TeamPCP Supply Chain Campaign advisory. Response served by uvicorn at `Sun, 14 Jun 2026 13:36:01 GMT`.*

---

## 12. Ethics & Compliance

This tool is built to be a **responsible member of the OSINT community**.

- **Respect robots.txt:** The fetcher includes `time.sleep(0.2)` delays between requests and sends a descriptive `User-Agent` header to identify itself to server operators.
- **No private sources:** The pipeline does not scrape behind login walls, bypass paywalls, or access any non-public content.
- **Cite all sources:** Every cluster in the daily brief includes direct URLs back to the original authors and publications.
- **No fabrication:** The deterministic mode never generates text beyond what is in the source material. The LLM prompt explicitly prohibits inventing exploitation claims without evidence.
- **Public feeds only:** All configured sources (CISA, NVD, SANS ISC) are official public advisory channels intended for broad distribution.

---

## 13. Future Improvements

| Feature | Description |
|---------|-------------|
| **STIX/TAXII Export** | Export clusters and IOCs in STIX 2.1 format for native integration with enterprise Threat Intelligence Platforms (TIPs) |
| **Watchlists** | Define organization-specific CVEs, threat actors, or technology stacks to receive priority flagging |
| **EPSS Scoring** | Integrate the Exploit Prediction Scoring System to rank CVEs by likelihood of active exploitation |
| **Alerting** | Push high-severity clusters directly to Slack, Microsoft Teams, or PagerDuty |
| **Sentence Transformers** | Replace TF-IDF + KMeans with semantic embeddings (e.g. `all-MiniLM-L6-v2`) for higher-quality clustering |
| **Historical Trending** | Track IOC and topic frequency over time to surface emerging threat patterns |
| **Web Dashboard** | A Streamlit or Next.js frontend to replace the raw JSON API with a visual analyst interface |
| **Docker Compose** | Containerize the full pipeline for one-command deployment |

---

## Quick Reference — All Commands

```bash
# Run the full pipeline
python -m src.fetch.fetch_rss
python -m src.dedupe.dedupe
python -m src.cluster.cluster
python -m src.extract.enrich_items
python -m src.reporting.build_brief

# Start the API server
uvicorn src.api.app:app --reload --port 8000

# View the brief
curl http://127.0.0.1:8000/brief
# or open: http://127.0.0.1:8000/docs
```

> **Note:** Always run commands from the project root (`osint-threat-summarizer/`) and always use `python -m src.module.script` — not `python src/module/script.py` — to avoid Python module import path errors.

---

*Built by Israel Mbiyavanga David — Part of a broader AI-driven cybersecurity toolchain.*
