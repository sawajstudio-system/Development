import pathlib
from Provider import elevenlabs

def synthesize_audio(text: str, output_path: str = "tmp/narration.mp3", voice_id: str | None = None) -> str | None:
    cleaned = " ".join((text or "").split()).strip()
    if not cleaned:
        return None
    audio_bytes = elevenlabs.text_to_speech(text=cleaned, voice_id=voice_id)
    if not audio_bytes:
        return None
    p = pathlib.Path(output_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(audio_bytes)
    return str(p)

def run(*args, **kwargs):
    return synthesize_audio(text=kwargs.get("text") or (args[0] if args else ""), output_path=kwargs.get("output_path", "tmp/narration.mp3"), voice_id=kwargs.get("voice_id"))
