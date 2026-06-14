from typing import Any, Dict, List
from collections import Counter

def summarize_cluster(items: List[Dict[str, Any]]) -> Dict[str, Any]:
    titles = [it.get("title", "") for it in items]
    links = [it.get("link", "") for it in items]

    all_cves = []
    all_domains = []
    all_ips = []
    for it in items:
        iocs = it.get("iocs", {})
        all_cves += iocs.get("cves", [])
        all_domains += iocs.get("domains", [])
        all_ips += iocs.get("ips", [])

    top_cves = [c for c, _ in Counter(all_cves).most_common(10)]
    top_domains = [d for d, _ in Counter(all_domains).most_common(10)]
    top_ips = [ip for ip, _ in Counter(all_ips).most_common(10)]

    headline = titles[0] if titles else "Cluster summary"

    return {
        "headline": headline,
        "item_count": len(items),
        "top_titles": titles[:5],
        "sources": links[:5],
        "iocs": {
            "cves": top_cves,
            "domains": top_domains,
            "ips": top_ips
        }
    }
