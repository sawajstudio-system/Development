import os
from stock_media23.pexels_video_fetching5 import fetch_pexels_video
from config9.paths3 import TEMP_DIR
def fetch_online_media(query, mode, width, height, duration_sec, offline_allowed=False):
    out_path = TEMP_DIR / "stock_video.mp4"
    fetch_pexels_video("mosque night islamic architecture", out_path)
    return str(out_path)
