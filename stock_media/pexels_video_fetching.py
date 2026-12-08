import os, random, requests
from pathlib import Path
from config.paths import track_used
from engine.history_worker import is_video_used, mark_video_used

FACE_WORDS = {"face", "portrait", "selfie", "person", "people", "man", "woman", "girl", "boy", "crowd", "smile"}

def fetch_pexels(query: str, output_path: str, orientation: str = "portrait"):
    key = (os.getenv("PEXELS_API_KEY") or "").strip()
    if not key:
        return None
    try:
        r = requests.get(
            "https://api.pexels.com/videos/search",
            params={"query": f"{query} scenery nature no people", "orientation": orientation, "page": random.randint(1, 8), "per_page": 15},
            headers={"Authorization": key},
            timeout=15,
        )
        if r.status_code == 200:
            vids = [v for v in r.json().get("videos", []) if not any(w in f"{v.get('url','')} {v.get('image','')}".lower() for w in FACE_WORDS)]
            random.shuffle(vids)
            for v in vids:
                uid = f"pexels:{v.get('id')}"
                if is_video_used(uid):
                    continue
                files = sorted(v.get("video_files", []), key=lambda f: f.get("width", 0), reverse=True)
                mp4s = [f for f in files if f.get("file_type") == "video/mp4" and f.get("width", 0) <= 1920]
                chosen = (mp4s or files)[0] if (mp4s or files) else None
                if chosen and chosen.get("link"):
                    data = requests.get(chosen["link"], timeout=35).content
                    if len(data) > 15000:
                        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                        Path(output_path).write_bytes(data)
                        mark_video_used(uid)
                        track_used("stock_media/pexels_video_fetching.py")
                        return output_path
    except Exception:
        pass
    return None
