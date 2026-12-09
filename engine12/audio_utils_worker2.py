import subprocess
from config9.paths3 import track_used

def get_audio_duration(audio_path: str) -> float:
    track_used("engine12/audio_utils_worker2.py")
    try:
        out = subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                audio_path,
            ],
            text=True,
        ).strip()
        return max(float(out), 6.0)
    except Exception:
        return 15.0
