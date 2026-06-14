import json
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans

INP = Path("data/processed/items_deduped.jsonl")
OUT = Path("data/processed/items_clustered.jsonl")
OUT.parent.mkdir(parents=True, exist_ok=True)

def load_items() -> List[Dict[str, Any]]:
    items = []
    with INP.open("r", encoding="utf-8") as fp:
        for line in fp:
            items.append(json.loads(line))
    return items

def main():
    items = load_items()
    texts = [(it.get("title", "") + " " + it.get("summary", "")) for it in items]

    # Heuristic for number of clusters
    n = len(items)
    k = max(2, min(10, n // 6))

    vec = TfidfVectorizer(max_features=5000, stop_words="english")
    X = vec.fit_transform(texts)

    model = KMeans(n_clusters=k, n_init="auto", random_state=42)
    labels = model.fit_predict(X)

    for it, lab in zip(items, labels):
        it["cluster_id"] = int(lab)

    with OUT.open("w", encoding="utf-8") as fp:
        for it in items:
            fp.write(json.dumps(it) + "\n")

    # Save vectorizer + cluster model for reuse
    import joblib
    Path("src/models").mkdir(parents=True, exist_ok=True)
    joblib.dump(vec, "src/models/tfidf.joblib")
    joblib.dump(model, "src/models/kmeans.joblib")

if __name__ == "__main__":
    main()
