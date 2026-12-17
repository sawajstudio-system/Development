import os, pathlib
from Provider import elevenlabs

def synthesize_narration(text: str, output_audio_path: str = "tmp/narration.mp3", voice_id: str | None = None) -> str | None:
    cleaned = " ".join((text or "").split()).strip()
    if not cleaned:
        return None
    if not (os.getenv("ELEVENLABS_API_KEY") or "").strip():
        return None
    audio_bytes = elevenlabs.text_to_speech(text=cleaned, voice_id=voice_id)
    if not audio_bytes:
        return None
    out = pathlib.Path(output_audio_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(audio_bytes)
    return str(out)

def run(*args, **kwargs):
    return synthesize_narration(text=kwargs.get("text") or (args[0] if args else ""), output_audio_path=kwargs.get("output_audio_path", "tmp/narration.mp3"), voice_id=kwargs.get("voice_id"))
