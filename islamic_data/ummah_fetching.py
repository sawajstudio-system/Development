from config.paths import track_used
from ai_text.translator_fetching import generate_ai_text

def fetch_ummah_quote(topic: str = "good character and unity") -> dict:
    track_used("islamic_data/ummah_fetching.py")
    ans = generate_ai_text(f"Write one brief uplifting Islamic reminder on {topic} in Hindi.", 180)
    return {"source": "Sawaj Reminder", "hindi": ans or "अच्छा अखलाक और सब्र ईमान की खूबसूरती है।"}
