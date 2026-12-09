import os
from stock_media23.pexels_video_fetching5 import fetch_pexels_video
from config9.paths3 import TEMP_DIR
def fetch_online_media(query, mode, width, height, duration_sec, offline_allowed=False):
    out_path = TEMP_DIR / "stock_video.mp4"
    query_str = str(query.get("intro_en", "islamic"))[:50] if isinstance(query, dict) else str(query)[:50]
    fetch_pexels_video(query_str, out_path)
    return str(out_path)
