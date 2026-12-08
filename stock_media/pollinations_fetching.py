import os, urllib.parse, requests
from pathlib import Path
from config.paths import track_used

def fetch_pollinations_image(prompt: str, output_path: str | None = None) -> str | None:
    track_used("stock_media/pollinations_fetching.py")
    key = (os.getenv("POLLINATIONS_API_KEY") or "").strip()
    if not key or not prompt:
        return None
    try:
        q = urllib.parse.quote(prompt.strip())
        r = requests.get(f"https://image.pollinations.ai/prompt/{q}", headers={"Authorization": f"Bearer {key}"}, timeout=25)
        if r.status_code == 200 and len(r.content) > 5000 and output_path:
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            Path(output_path).write_bytes(r.content)
            return output_path
    except Exception:
        pass
    return None
