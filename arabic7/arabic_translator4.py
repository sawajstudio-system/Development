from config9.paths3 import track_used
from ai_text6.translator_fetching10 import translate_text

def to_arabic(text: str) -> str:
    track_used("arabic7/arabic_translator4.py")
    return translate_text(text, "Arabic")
