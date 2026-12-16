import os
from Provider import elevenlabs

def synthesize_narration(text, output_audio_path="tmp/narration.mp3", voice_id=None):
    cleaned = " ".join((text or "").split()).strip()
    if not cleaned:
        return None
    if not (os.getenv("ELEVENLABS_API_KEY") or "").strip():
        return None
    os.makedirs(os.path.dirname(os.path.abspath(output_audio_path)), exist_ok=True)
    audio_bytes = elevenlabs.text_to_speech(text=cleaned, voice_id=voice_id)
    if not audio_bytes:
        return None
    with open(output_audio_path, "wb") as f:
        f.write(audio_bytes)
    return output_audio_path

def run(*args, **kwargs):
    return synthesize_narration(text=kwargs.get("text") or (args[0] if args else ""), output_audio_path=kwargs.get("output_audio_path", "tmp/narration.mp3"), voice_id=kwargs.get("voice_id"))
