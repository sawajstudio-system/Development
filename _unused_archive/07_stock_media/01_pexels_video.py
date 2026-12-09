import os
import random
from pathlib import Path
import requests


def fetch_pexels_video(query: str, out_path: str, orientation: str = "portrait") -> str | None:
    key = (os.getenv("PEXELS_API_KEY") or "").strip()
    if not key:
        return None
    resp = requests.get(
        "https://api.pexels.com/videos/search",
        headers={"Authorization": key},
        params={"query": query, "orientation": orientation, "page": random.randint(1, 5), "per_page": 10},
        timeout=20,
    )
    resp.raise_for_status()
    vids = resp.json().get("videos", [])
    random.shuffle(vids)
    for vid in vids:
        vfiles = vid.get("video_files", [])
        if vfiles:
            blob = requests.get(vfiles[0]["link"], timeout=40).content
            if len(blob) > 10000:
                target = Path(out_path)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(blob)
                return str(target)
    return None
