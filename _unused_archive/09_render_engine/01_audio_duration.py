import math
import subprocess
from pathlib import Path


def probe_audio_duration(audio_path: str | None, fallback_sec: float = 50.0) -> float:
    if not audio_path or not Path(audio_path).exists():
        return fallback_sec
    try:
        cmd = [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path),
        ]
        val = float(subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL).strip())
        return val if math.isfinite(val) and val > 1.0 else fallback_sec
    except Exception:
        return fallback_sec
