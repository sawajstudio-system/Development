from pathlib import Path
from config.paths import track_used

def prepare_music_track(p: str | None) -> str | None:
    track_used("engine/music_mixer_worker.py")
    if not p:
        return None
    fp = Path(p)
    return str(fp) if fp.exists() and fp.stat().st_size > 500 else None
