import os
from config9.paths3 import track_used

def generate_unreal_tts(text: str, out_path: str) -> bool:
    track_used("tts_voice25/unreal_tts_fetching5.py")
    api_key = os.getenv("TANVO_API_KEY", "").strip()
    if not api_key:
        return False
    return False
