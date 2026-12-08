import os, requests
from pathlib import Path
from config.paths import track_used
from tts_voice.tts_base import clean_tts_text

def synth_elevenlabs(text: str, output_path: str):
    key = (os.getenv("ELEVENLABS_API_KEY") or "").strip()
    if not key:
        return None
    voice_id = (os.getenv("ELEVENLABS_VOICE_ID") or "pNInz6obpgDQGcFmaJgB").strip()
    try:
        r = requests.post(
            f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}",
            headers={"xi-api-key": key, "Content-Type": "application/json"},
            json={"text": clean_tts_text(text), "model_id": "eleven_multilingual_v2"},
            timeout=60,
        )
        if r.status_code == 200 and len(r.content) > 1000:
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            Path(output_path).write_bytes(r.content)
            track_used("tts_voice/elevenlabs_fetching.py")
            return output_path
    except Exception:
        pass
    return None
