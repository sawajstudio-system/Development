import os
import requests
from config9.paths3 import track_used

def generate_elevenlabs_tts(text: str, out_path: str) -> bool:
    track_used("tts_voice25/elevenlabs_fetching3.py")
    api_key = os.getenv("ELEVENLABS_API_KEY", "").strip()
    voice_id = os.getenv("ELEVENLABS_VOICE_ID", "pNInz6obpgDQGcFmaJgB").strip()
    if not api_key:
        return False
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    resp = requests.post(
        url,
        headers={"xi-api-key": api_key, "Content-Type": "application/json"},
        json={"text": text, "model_id": "eleven_multilingual_v2"},
        timeout=40,
    )
    if resp.status_code == 200:
        with open(out_path, "wb") as handle:
            handle.write(resp.content)
        return True
    return False
