from config.paths import track_used
from ai_text.translator_fetching import generate_ai_text

def fetch_quran_verse(topic: str = "patience and gratitude") -> dict:
    track_used("islamic_data/qf_fetching.py")
    ans = generate_ai_text(f"Give one short authentic Quran reflection on {topic} in Hindi.", 180)
    return {"source": "Quran", "hindi": ans or "निश्चय ही हर कठिनाई के साथ आसानी है।"}
