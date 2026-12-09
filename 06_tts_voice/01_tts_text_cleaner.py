def clean_tts_text(text: str) -> str:
    return " ".join((text or "").split())
