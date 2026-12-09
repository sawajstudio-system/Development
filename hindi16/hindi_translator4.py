from config9.paths3 import track_used
from ai_text6.translator_fetching10 import translate_text

def to_hindi(text: str) -> str:
    track_used("hindi16/hindi_translator4.py")
    return translate_text(text, "Hindi")
