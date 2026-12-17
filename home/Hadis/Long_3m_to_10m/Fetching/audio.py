"""Hadis Long Fetching: Narration audio generator."""
from home.Common import voiceover_helper


def fetch_long_audio(text: str, output_path: str = "tmp/voice_long.mp3"):
    return voiceover_helper.synthesize_narration(text=text, output_audio_path=output_path)


def run(*args, **kwargs):
    return fetch_long_audio(text=kwargs.get("text") or (args[0] if args else ""), output_path=kwargs.get("output_path", "tmp/voice_long.mp3"))
