import random
from config.paths import track_used
INTRO_THEMES = [{
    "studio_color": "#FFD166", "date_color": "#FFF3D6", "name_color": "#FFD700",
    "num_color": "#F8EDEB", "accent_color": "#FFD166", "smoke_rgba": (220, 215, 205, 38),
    "particle_color": "#FFE082", "fonts": ["Amiri-Bold.ttf", "Lora-Regular.ttf", "Montserrat-Bold.ttf"],
}]
def pick_intro_theme(seed=None):
    track_used("intro_3_to_5sec/palette.py")
    return random.choice(INTRO_THEMES)
