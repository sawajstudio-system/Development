from config9.paths3 import track_used

def format_arabic(text: str) -> str:
    track_used("arabic7/arabic2.py")
    return (text or "").strip()
