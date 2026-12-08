from config.paths import track_used
from ai_text.translator_fetching import translate_text

def to_hindi(en_text: str) -> str:
    track_used("hindi/hindi_translator.py")
    cleaned = (en_text or "").strip()
    if not cleaned:
        return "कर्मों का दारोमदार नियतों पर है"
    return translate_text(cleaned, "hi") or "कर्मों का दारोमदार नियतों पर है"
