import os
import random
import subprocess
import time
import requests
from config9.paths3 import TEMP_DIR, track_used

def get_videos(mode: str = "story") -> list:
    track_used("stock_media23/step4_video.py")
    count_map = {"story": 2, "short": 4, "long": 8}
    num = count_map.get((mode or "story").lower(), 2)
    queries = [
        "mosque cinematic",
        "islamic calligraphy",
        "quran pages",
        "sunset sky clouds",
        "calm nature light",
        "islamic architecture",
        "starry night sky",
        "peaceful water reflection",
    ]
    random.shuffle(queries)
    api_key = (os.getenv("PEXELS_API_KEY") or "").strip()
    downloaded = []

    for i in range(num):
        out_path = TEMP_DIR / f"stock_{mode}_{i}.mp4"
        if not api_key:
            break
        for _ in range(2):
            try:
                q = queries[i % len(queries)]
                resp = requests.get(
                    f"https://api.pexels.com/videos/search?query={q}&orientation=portrait&per_page=3",
                    headers={"Authorization": api_key},
                    timeout=25,
                )
                if resp.status_code == 200:
                    vids = resp.json().get("videos") or []
                    chosen_link = None
                    for v in vids:
                        for vf in v.get("video_files") or []:
                            if vf.get("link"):
                                chosen_link = vf["link"]
                                if (vf.get("width") or 0) >= 720:
                                    break
                        if chosen_link:
                            break
                    if chosen_link:
                        r = requests.get(chosen_link, stream=True, timeout=40)
                        if r.status_code == 200:
                            with open(out_path, "wb") as f:
                                for chunk in r.iter_content(chunk_size=1024 * 1024):
                                    f.write(chunk)
                            if out_path.exists() and out_path.stat().st_size > 1024:
                                downloaded.append(str(out_path))
                                break
            except Exception:
                time.sleep(1)

    if not downloaded:
        fb = TEMP_DIR / "fallback_bg.mp4"
        subprocess.run(
            ["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x0b132b:s=1080x1920:r=30:d=12", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(fb)],
            check=True,
        )
        downloaded.append(str(fb))

    while len(downloaded) < num:
        downloaded.append(downloaded[len(downloaded) % len(downloaded)])

    return downloaded[:num]
