from config.paths import track_used

def clean_tts_text(text: str) -> str:
    track_used("tts_voice/tts_base.py")
    return " ".join((text or "").split())
