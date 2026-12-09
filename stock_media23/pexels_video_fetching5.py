import os
import random
import requests
from config9.paths3 import TEMP_DIR, track_used
from stock_media23.pixabay_video_fetching7 import fetch_pixabay_video
from stock_media23.pollinations_fetching8 import fetch_pollinations_image

def fetch_background_media(prefix: str) -> dict:
    track_used("stock_media23/pexels_video_fetching5.py")
    api_key = os.getenv("PEXELS_API_KEY", "").strip()
    queries = ["mosque night", "islamic architecture", "night sky stars", "lantern ramadan"]
    if api_key:
        try:
            resp = requests.get(
                "https://api.pexels.com/videos/search",
                headers={"Authorization": api_key},
                params={"query": random.choice(queries), "orientation": "portrait", "per_page": 10},
                timeout=20,
            ).json()
            videos = resp.get("videos", [])
            if videos:
                vfiles = random.choice(videos).get("video_files", [])
                hd_files = [item for item in vfiles if item.get("width", 0) >= 720] or vfiles
                if hd_files:
                    link = hd_files[0]["link"]
                    out_file = TEMP_DIR / f"{prefix}_bg.mp4"
                    out_file.write_bytes(requests.get(link, timeout=40).content)
                    return {"type": "video", "path": str(out_file)}
        except Exception:
            pass

    pix = fetch_pixabay_video(prefix)
    if pix:
        return pix
    return fetch_pollinations_image(prefix)
