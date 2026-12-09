from config9.paths3 import track_used

ENGLISH_COLOR = "#F5B700"

def get_english_color() -> str:
    track_used("english13/english_colors3.py")
    return ENGLISH_COLOR
