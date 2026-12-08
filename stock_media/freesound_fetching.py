import os, subprocess, requests
from pathlib import Path
from config.paths import track_used

def fetch_freesound_music(duration: float, output_path: str):
    key = (os.getenv("FREESOUND_API_KEY") or "").strip()
    if key:
        try:
            r = requests.get(
                "https://freesound.org/apiv2/search/text/",
                params={"query": "soft ambient peaceful islamic", "token": key, "fields": "previews", "page_size": 5},
                timeout=15,
            )
            if r.status_code == 200:
                res = r.json().get("results", [])
                if res:
                    url = res[0].get("previews", {}).get("preview-hq-mp3")
                    if url:
                        raw = f"{output_path}.raw.mp3"
                        Path(raw).write_bytes(requests.get(url, timeout=30).content)
                        subprocess.run(
                            ["ffmpeg", "-y", "-stream_loop", "-1", "-i", raw, "-t", str(duration), "-c:a", "libmp3lame", "-b:a", "192k", output_path],
                            check=True,
                            capture_output=True,
                        )
                        Path(raw).unlink(missing_ok=True)
                        track_used("stock_media/freesound_fetching.py")
                        return output_path
        except Exception:
            pass
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", f"sine=frequency=110:duration={duration}", "-af", "volume=0.10", "-c:a", "libmp3lame", output_path],
        capture_output=True,
    )
    if Path(output_path).exists():
        track_used("stock_media/freesound_fetching.py")
        return output_path
    return None
