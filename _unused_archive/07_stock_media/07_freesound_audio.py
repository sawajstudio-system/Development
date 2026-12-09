import os
from pathlib import Path
import subprocess
import requests


def fetch_freesound_music(duration: float, out_path: str) -> str | None:
    key = (os.getenv("FREESOUND_API_KEY") or "").strip()
    if not key:
        return None
    resp = requests.get(
        "https://freesound.org/apiv2/search/text/",
        params={"query": "soft ambient peaceful islamic", "token": key, "fields": "previews", "page_size": 5},
        timeout=20,
    )
    resp.raise_for_status()
    results = resp.json().get("results", [])
    if not results:
        return None
    url = results[0].get("previews", {}).get("preview-hq-mp3")
    if not url:
        return None
    raw_path = Path(f"{out_path}.raw.mp3")
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    raw_path.write_bytes(requests.get(url, timeout=30).content)
    subprocess.run(
        ["ffmpeg", "-y", "-stream_loop", "-1", "-i", str(raw_path), "-t", str(duration), "-c:a", "libmp3lame", "-b:a", "192k", out_path],
        check=True,
        capture_output=True,
    )
    raw_path.unlink(missing_ok=True)
    return out_path if Path(out_path).exists() else None
