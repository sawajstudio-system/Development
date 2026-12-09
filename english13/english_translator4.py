from config9.paths3 import track_used
from ai_text6.translator_fetching10 import translate_text

def to_english(text: str) -> str:
    track_used("english13/english_translator4.py")
    return translate_text(text, "English")
