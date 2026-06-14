def cluster_prompt(cluster_summary: dict, items: list[dict]) -> str:
    return f"""
You are a threat intelligence analyst.

Given the cluster summary and the source items, write:
1) A short paragraph summarizing the theme
2) Why defenders should care
3) A short action checklist (3-7 bullets)
4) Call out CVEs and IOCs only if present

Do not invent details or claim exploitation without evidence.

Cluster summary:
{cluster_summary}

Source items (titles + snippets + links):
{items}
""".strip()
