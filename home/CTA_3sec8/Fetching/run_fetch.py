"""CTA Fetching: Combined CTA asset fetcher."""
from home.CTA_3sec8.Fetching import audio, text, visual


def run(*args, **kwargs):
    msg = kwargs.get("message", "Subscribe for daily trilingual Hadis")
    return {
        "text": text.fetch_cta_text(msg),
        "visual": visual.fetch_cta_visual(kwargs.get("query", "calm mosque night sky")),
        "audio": audio.fetch_cta_audio(msg) if kwargs.get("with_audio") else None,
    }
