import math, subprocess
from pathlib import Path
from config.paths import track_used

def get_audio_duration(audio_path: str | None, fallback: float = 50.0) -> float:
    track_used("engine/audio_utils_worker.py")
    if not audio_path or not Path(audio_path).exists():
        return fallback
    try:
        cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path)]
        val = float(subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL).strip())
        return val if math.isfinite(val) and val > 1.0 else fallback
    except Exception:
        return fallback
