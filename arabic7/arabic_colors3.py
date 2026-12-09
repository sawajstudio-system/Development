from config9.paths3 import track_used

ARABIC_COLOR = "#5CE1E6"

def get_arabic_color() -> str:
    track_used("arabic7/arabic_colors3.py")
    return ARABIC_COLOR
