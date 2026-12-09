import os
from pathlib import Path
import requests
from 06_tts_voice.01_tts_text_cleaner import clean_tts_text


def synth_elevenlabs_tts(text: str, out_path: str, voice_id: str = "pNInz6obpgDQGcFmaJgB") -> str | None:
    key = (os.getenv("ELEVENLABS_API_KEY") or "").strip()
    if not key:
        return None
    resp = requests.post(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}",
        headers={"xi-api-key": key, "Content-Type": "application/json"},
        json={"text": clean_tts_text(text), "model_id": "eleven_multilingual_v2"},
        timeout=60,
    )
    if resp.status_code == 200 and len(resp.content) > 1000:
        target = Path(out_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(resp.content)
        return str(target)
    return None
