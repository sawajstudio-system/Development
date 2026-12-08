import os, random, requests
from pathlib import Path
from config.paths import track_used
from engine.history_worker import is_video_used, mark_video_used

FACE_WORDS = {"face", "portrait", "selfie", "person", "people", "man", "woman", "girl", "boy", "crowd", "smile"}

def fetch_pixabay_vid(query: str, output_path: str, orientation: str = "portrait"):
    key = (os.getenv("PIXABAY_API_KEY") or "").strip()
    if not key:
        return None
    orient = "horizontal" if orientation == "landscape" else "vertical"
    try:
        r = requests.get(
            "https://pixabay.com/api/videos/",
            params={"key": key, "q": f"{query} nature landscape", "orientation": orient, "safesearch": "true", "page": random.randint(1, 6), "per_page": 15},
            timeout=15,
        )
        if r.status_code == 200:
            hits = [h for h in r.json().get("hits", []) if not any(w in str(h.get("tags", "")).lower() for w in FACE_WORDS)]
            random.shuffle(hits)
            for h in hits:
                uid = f"pixabay:{h.get('id')}"
                if is_video_used(uid):
                    continue
                url = (h.get("videos", {}).get("large") or h.get("videos", {}).get("medium") or {}).get("url")
                if url:
                    data = requests.get(url, timeout=35).content
                    if len(data) > 15000:
                        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                        Path(output_path).write_bytes(data)
                        mark_video_used(uid)
                        track_used("stock_media/pixabay_video_fetching.py")
                        return output_path
    except Exception:
        pass
    return None
