"""Hadis Long Render: Trilingual (Arabic, Hindi, English) overlay payload builder."""


def build_overlay_payload(arabic: str = "", hindi: str = "", english: str = "", reference: str = "") -> dict:
    return {
        "arabic": {"text": (arabic or "").strip(), "align": "right", "font_dir": "Asset/Font_download/Arabic"},
        "hindi": {"text": (hindi or "").strip(), "align": "center", "font_dir": "Asset/Font_download/Hindi"},
        "english": {"text": (english or "").strip(), "align": "center", "font_dir": "Asset/Font_download/English"},
        "reference": (reference or "").strip(),
    }


def run(*args, **kwargs):
    return build_overlay_payload(
        arabic=kwargs.get("arabic", ""),
        hindi=kwargs.get("hindi", ""),
        english=kwargs.get("english", ""),
        reference=kwargs.get("reference", ""),
    )
