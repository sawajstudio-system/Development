import os, random, requests
from pathlib import Path
from config.paths import track_used
from engine.history_worker import is_video_used, mark_video_used

def fetch_coverr(query: str, output_path: str):
    key = (os.getenv("COVERR_API_KEY") or "").strip()
    if not key:
        return None
    try:
        r = requests.get(
            "https://api.coverr.co/videos",
            params={"query": f"{query} nature", "page": random.randint(1, 5), "page_size": 15},
            headers={"Authorization": f"Bearer {key}"},
            timeout=15,
        )
        if r.status_code == 200:
            hits = r.json().get("hits", [])
            random.shuffle(hits)
            for h in hits:
                uid = f"coverr:{h.get('id')}"
                if is_video_used(uid):
                    continue
                url = h.get("urls", {}).get("mp4")
                if url:
                    data = requests.get(url, timeout=35).content
                    if len(data) > 15000:
                        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
                        Path(output_path).write_bytes(data)
                        mark_video_used(uid)
                        track_used("stock_media/coverr_fetching.py")
                        return output_path
    except Exception:
        pass
    return None
