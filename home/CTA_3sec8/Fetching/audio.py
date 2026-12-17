"""CTA Fetching: CTA narration audio helper."""
from home.Common import voiceover_helper


def fetch_cta_audio(text: str = "Subscribe for daily trilingual Hadis", output_path: str = "tmp/cta_audio.mp3"):
    return voiceover_helper.synthesize_narration(text=text, output_audio_path=output_path)


def run(*args, **kwargs):
    return fetch_cta_audio(text=kwargs.get("text", "Subscribe for daily trilingual Hadis"), output_path=kwargs.get("output_path", "tmp/cta_audio.mp3"))
