"""Intro Fetching: Intro audio helper."""
from home.Common import voiceover_helper


def fetch_intro_audio(text: str = "", output_path: str = "tmp/intro_audio.mp3"):
    if not (text or "").strip():
        return None
    return voiceover_helper.synthesize_narration(text=text, output_audio_path=output_path)


def run(*args, **kwargs):
    return fetch_intro_audio(text=kwargs.get("text", ""), output_path=kwargs.get("output_path", "tmp/intro_audio.mp3"))
