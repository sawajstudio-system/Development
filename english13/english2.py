import re
from config9.paths3 import track_used

def format_english(text: str) -> str:
    track_used("english13/english2.py")
    clean = re.sub(r"\s+", " ", (text or "")).strip()
    words = clean.split()
    return " ".join(words[:2])
