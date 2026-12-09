import random
import urllib.parse
import requests
from config9.paths3 import TEMP_DIR, track_used

def fetch_pollinations_image(prefix: str) -> dict:
    track_used("stock_media23/pollinations_fetching8.py")
    prompts = [
        "majestic grand mosque at night warm golden lights dark moody sky vertical 9:16",
        "islamic dome architecture night stars serene golden lanterns vertical 9:16",
    ]
    encoded = urllib.parse.quote(random.choice(prompts))
    seed = random.randint(1, 99999)
    url = f"https://image.pollinations.ai/prompt/{encoded}?width=1080&height=1920&seed={seed}&nologo=true"
    out_file = TEMP_DIR / f"{prefix}_bg.png"
    try:
        out_file.write_bytes(requests.get(url, timeout=45).content)
        return {"type": "image", "path": str(out_file)}
    except Exception:
        return {"type": "none", "path": ""}
