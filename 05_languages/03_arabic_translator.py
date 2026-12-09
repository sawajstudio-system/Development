from 04_ai_script.11_shared_translator import translate_shared


def to_arabic(text: str) -> str:
    return translate_shared(text, "ar") or "إنما الأعمال بالنيات"
