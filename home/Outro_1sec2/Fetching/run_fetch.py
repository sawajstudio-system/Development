"""Outro Fetching: Combined Outro asset fetcher."""
from home.Outro_1sec2.Fetching import audio, text, visual


def run(*args, **kwargs):
    closing = kwargs.get("closing_text", "JazakAllah Khair for watching")
    return {
        "text": text.fetch_outro_text(closing),
        "visual": visual.fetch_outro_visual(kwargs.get("query", "calm mosque night sky")),
        "audio": audio.fetch_outro_audio(closing) if kwargs.get("with_audio") else None,
    }
