"""Provider: Festival and spiritual visual style preset helper."""


def get_style_preset(style_name: str = "ramadan_calm") -> dict:
    presets = {
        "ramadan_calm": {"palette": ["#0F172A", "#F59E0B", "#FEF3C7"], "font_lang": "arabic", "mood": "serene"},
        "daily_hadis": {"palette": ["#111827", "#10B981", "#ECFDF5"], "font_lang": "hindi", "mood": "reflective"},
        "golden_hour": {"palette": ["#1E293B", "#F97316", "#FFF7ED"], "font_lang": "english", "mood": "warm"},
    }
    return presets.get((style_name or "daily_hadis").lower(), presets["daily_hadis"])


def run(*args, **kwargs):
    return get_style_preset(style_name=kwargs.get("style_name") or (args[0] if args else "daily_hadis"))
