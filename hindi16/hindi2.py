import re
from config9.paths3 import track_used

def format_hindi(text: str) -> str:
    track_used("hindi16/hindi2.py")
    clean = re.sub(r"\s+", " ", (text or "")).strip()
    words = clean.split()
    return " ".join(words[:2])
