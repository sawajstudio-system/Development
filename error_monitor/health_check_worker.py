import shutil
from config.paths import track_used

def check_ffmpeg() -> bool:
    track_used("error_monitor/health_check_worker.py")
    return shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None
