from config.paths import track_used
from ai_text.translator_fetching import translate_text

def to_arabic(en_text: str) -> str:
    track_used("arabic/arabic_translator.py")
    cleaned = (en_text or "").strip()
    if not cleaned:
        return "إنما الأعمال بالنيات"
    return translate_text(cleaned, "ar") or "إنما الأعمال بالنيات"
