"""Intro Fetching: Combined Intro asset fetcher."""
from home.Intro_1sec3.Fetching import emoji, sticker, style, text, visual


def run(*args, **kwargs):
    return {
        "text": text.fetch_intro_text(kwargs.get("title", "Sawajstudio Hadis"), kwargs.get("subtitle", "Arabic • Hindi • English")),
        "visual": visual.fetch_intro_visual(kwargs.get("query", "golden hour sky clouds")),
        "style": style.get_style_preset(kwargs.get("style_name", "daily_hadis")),
        "emoji": emoji.resolve_emoji(kwargs.get("emoji_hex", "2728")),
        "sticker": sticker.resolve_sticker(kwargs.get("sticker_name", "sparkles")),
    }
