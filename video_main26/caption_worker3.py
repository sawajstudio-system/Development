from config9.paths3 import track_used

def normalize_two_words(text: str, default_text: str = "") -> str:
    track_used("video_main26/caption_worker3.py")
    words = [w.strip() for w in (text or "").replace("\\N", " ").split() if w.strip()]
    if not words:
        return default_text
    return " ".join(words[:2])
