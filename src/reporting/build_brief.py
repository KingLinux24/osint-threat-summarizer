import json
from pathlib import Path
from collections import defaultdict

from src.summarize.deterministic import summarize_cluster
from src.llm.client import llm_enabled, generate_text
from src.llm.prompts import cluster_prompt

INP = Path("data/processed/items_enriched.jsonl")
OUT_JSON = Path("data/processed/daily_brief.json")
OUT_MD = Path("docs/examples/daily_brief.md")

def load_items():
    items = []
    with INP.open("r", encoding="utf-8") as fp:
        for line in fp:
            items.append(json.loads(line))
    return items

def main():
    items = load_items()
    by_cluster = defaultdict(list)
    for it in items:
        by_cluster[it.get("cluster_id", -1)].append(it)

    clusters = []
    for cid, group in sorted(by_cluster.items(), key=lambda x: len(x[1]), reverse=True):
        base = summarize_cluster(group)

        # Optional LLM enhancement
        if llm_enabled():
            prompt = cluster_prompt(base, group[:8])
            base["llm_summary"] = generate_text(prompt)

        clusters.append({"cluster_id": cid, "summary": base})

    brief = {
        "total_items": len(items),
        "cluster_count": len(clusters),
        "clusters": clusters
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(brief, indent=2), encoding="utf-8")

    # Markdown
    md = []
    md.append("# Daily Threat Intelligence Brief")
    md.append("")
    md.append(f"Total items: {brief['total_items']}")
    md.append(f"Clusters: {brief['cluster_count']}")
    md.append("")

    for c in clusters[:8]:
        s = c["summary"]
        md.append(f"## Cluster {c['cluster_id']}: {s['headline']}")
        md.append(f"Items: {s['item_count']}")
        md.append("")
        md.append("Top sources:")
        for t, l in zip(s["top_titles"], s["sources"]):
            md.append(f"- {t} ({l})")
        md.append("")
        md.append("IOCs:")
        md.append(f"- CVEs: {', '.join(s['iocs']['cves']) if s['iocs']['cves'] else 'None found'}")
        md.append(f"- Domains: {', '.join(s['iocs']['domains']) if s['iocs']['domains'] else 'None found'}")
        md.append(f"- IPs: {', '.join(s['iocs']['ips']) if s['iocs']['ips'] else 'None found'}")
        md.append("")
        if "llm_summary" in s:
            md.append("Analyst summary:")
            md.append(s["llm_summary"])
            md.append("")

    OUT_MD.write_text("\n".join(md), encoding="utf-8")

if __name__ == "__main__":
    main()
