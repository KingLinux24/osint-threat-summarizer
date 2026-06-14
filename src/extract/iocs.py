import re
from typing import Dict, List, Set

RE_IP = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
RE_DOMAIN = re.compile(r"\b([a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}\b")
RE_SHA256 = re.compile(r"\b[a-fA-F0-9]{64}\b")
RE_MD5 = re.compile(r"\b[a-fA-F0-9]{32}\b")
RE_CVE = re.compile(r"\bCVE-\d{4}-\d{4,7}\b", re.IGNORECASE)

def extract_iocs(text: str) -> Dict[str, List[str]]:
    ips: Set[str] = set(RE_IP.findall(text))
    domains: Set[str] = set(RE_DOMAIN.findall(text))
    sha256: Set[str] = set(RE_SHA256.findall(text))
    md5: Set[str] = set(RE_MD5.findall(text))
    cves: Set[str] = set(m.upper() for m in RE_CVE.findall(text))

    # Basic filtering to reduce false domains (very naive; keep simple)
    noisy = {"example.com", "localhost"}
    domains = {d for d in domains if d.lower() not in noisy}

    return {
        "ips": sorted(ips),
        "domains": sorted(domains),
        "sha256": sorted(sha256),
        "md5": sorted(md5),
        "cves": sorted(cves)
    }
