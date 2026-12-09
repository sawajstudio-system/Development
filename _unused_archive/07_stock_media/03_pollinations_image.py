import os
import random
import urllib.parse
from pathlib import Path
import requests


def fetch_pollinations_image(prompt: str, out_path: str, width: int = 1080, height: int = 1920) -> str | None:
    _ = (os.getenv("POLLINATIONS_API_KEY") or "").strip()
    encoded = urllib.parse.quote(prompt)
    seed = random.randint(1, 99999)
    url = f"https://image.pollinations.ai/prompt/{encoded}?width={width}&height={height}&seed={seed}&nologo=true"
    blob = requests.get(url, timeout=45).content
    if len(blob) > 2000:
        target = Path(out_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(blob)
        return str(target)
    return None
