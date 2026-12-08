from config.paths import track_used

def classify_error(err: Exception | str) -> str:
    track_used("error_monitor/error_classifier.py")
    msg = str(err or "").lower()
    if "timeout" in msg or "connection" in msg or "http" in msg:
        return "NETWORK"
    if "ffmpeg" in msg or "ffprobe" in msg or "codec" in msg:
        return "MEDIA_RENDER"
    if "permission" in msg or "file" in msg or "path" in msg:
        return "FILESYSTEM"
    return "RUNTIME"
