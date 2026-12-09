import os
import random
import requests
from config9.paths3 import TEMP_DIR, track_used

def fetch_pixabay_video(prefix: str):
    track_used("stock_media23/pixabay_video_fetching7.py")
    api_key = os.getenv("PIXABAY_API_KEY", "").strip()
    if not api_key:
        return None
    try:
        resp = requests.get(
            "https://pixabay.com/api/videos/",
            params={"key": api_key, "q": "mosque night stars", "per_page": 10},
            timeout=20,
        ).json()
        hits = resp.get("hits", [])
        if hits:
            url = random.choice(hits)["videos"]["medium"]["url"]
            out_file = TEMP_DIR / f"{prefix}_bg.mp4"
            out_file.write_bytes(requests.get(url, timeout=40).content)
            return {"type": "video", "path": str(out_file)}
    except Exception:
        pass
    return None
