from config.paths import track_used

def to_english(en_text: str) -> str:
    track_used("english/english_translator.py")
    return " ".join((en_text or "").strip().split())
