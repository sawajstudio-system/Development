import random
from config9.paths3 import track_used

def get_badge_dot(lang: str) -> str:
    track_used("emoji11/emoji_loader_worker2.py")
    dots = {"ar": "🟢", "hi": "🔴", "en": "🟡"}
    return dots.get(lang, "•")

def get_islamic_emojis() -> str:
    track_used("emoji11/emoji_loader_worker2.py")
    return random.choice(["✨", "🌙", "🕌", "🤲", "📖", "💫"])
