import random
from config9.paths3 import track_used

def pick_dynamic_fonts() -> tuple:
    track_used("video_main26/ass_builder_worker2.py")
    ar_font = random.choice(["Noto Naskh Arabic", "Cairo"])
    hi_font = random.choice(["Mukta", "Noto Sans Devanagari"])
    en_font = random.choice(["Oswald", "Montserrat"])
    return ar_font, hi_font, en_font
