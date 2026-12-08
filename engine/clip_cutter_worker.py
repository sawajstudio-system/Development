from pathlib import Path
from config.paths import track_used

def verify_bg_clip(p: str | None) -> str | None:
    track_used("engine/clip_cutter_worker.py")
    if not p:
        return None
    fp = Path(p)
    return str(fp) if fp.exists() and fp.stat().st_size > 1000 else None
