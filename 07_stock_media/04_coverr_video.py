import os
import random
from pathlib import Path
import requests


def fetch_coverr_video(query: str, out_path: str) -> str | None:
    key = (os.getenv("COVERR_API_KEY") or "").strip()
    if not key:
        return None
    resp = requests.get(
        "https://api.coverr.co/videos",
        headers={"Authorization": f"Bearer {key}"},
        params={"query": query, "page": random.randint(1, 4), "page_size": 10},
        timeout=20,
    )
    resp.raise_for_status()
    hits = resp.json().get("hits", [])
    random.shuffle(hits)
    for hit in hits:
        url = hit.get("urls", {}).get("mp4")
        if url:
            blob = requests.get(url, timeout=40).content
            if len(blob) > 10000:
                target = Path(out_path)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(blob)
                return str(target)
    return None
