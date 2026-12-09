import os
import random
from pathlib import Path
import requests


def fetch_pixabay_video(query: str, out_path: str, orientation: str = "portrait") -> str | None:
    key = (os.getenv("PIXABAY_API_KEY") or "").strip()
    if not key:
        return None
    orient = "horizontal" if orientation == "landscape" else "vertical"
    resp = requests.get(
        "https://pixabay.com/api/videos/",
        params={"key": key, "q": query, "orientation": orient, "page": random.randint(1, 4), "per_page": 10},
        timeout=20,
    )
    resp.raise_for_status()
    hits = resp.json().get("hits", [])
    random.shuffle(hits)
    for hit in hits:
        url = hit.get("videos", {}).get("large", {}).get("url")
        if url:
            blob = requests.get(url, timeout=40).content
            if len(blob) > 10000:
                target = Path(out_path)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(blob)
                return str(target)
    return None
