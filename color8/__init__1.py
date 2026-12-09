import random
from config9.paths3 import track_used

THEMES = [
    {"bg": "#0B132B", "card": "#1C2541", "ar": "#5CE1E6", "hi": "#FF2E93", "en": "#F5B700"},
    {"bg": "#101820", "card": "#1E2A38", "ar": "#4ADE80", "hi": "#FB7185", "en": "#FACC15"},
    {"bg": "#1A1423", "card": "#2D233C", "ar": "#38BDF8", "hi": "#F43F5E", "en": "#FBBF24"},
    {"bg": "#0F172A", "card": "#1E293B", "ar": "#2DD4BF", "hi": "#EC4899", "en": "#EAB308"},
]

def pick_random_theme() -> dict:
    track_used("color8/__init__1.py")
    return random.choice(THEMES)
