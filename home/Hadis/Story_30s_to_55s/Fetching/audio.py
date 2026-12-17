"""Hadis Story Fetching: Story narration audio helper."""
from home.Common import voiceover_helper


def run(*args, **kwargs):
    return voiceover_helper.synthesize_narration(
        text=kwargs.get("text") or (args[0] if args else ""),
        output_audio_path=kwargs.get("output_audio_path", "tmp/voice_story.mp3"),
    )
