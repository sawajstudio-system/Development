import random
from config9.paths3 import track_used

def get_cinematic_eq() -> str:
    track_used("video_main26/visual_fx_worker9.py")
    presets = [
        "eq=brightness=0.04:contrast=1.15:saturation=1.20",
        "eq=brightness=0.02:contrast=1.20:saturation=1.15",
        "eq=brightness=0.05:contrast=1.12:saturation=1.25",
    ]
    return random.choice(presets)
