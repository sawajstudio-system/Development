from config9.paths3 import track_used

HINDI_COLOR = "#FF2E93"

def get_hindi_color() -> str:
    track_used("hindi16/hindi_colors3.py")
    return HINDI_COLOR
