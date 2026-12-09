import urllib.request
from config9.paths3 import FONTS_DIR, track_used

FONT_URLS = {
    "NotoSansDevanagari-Bold.ttf": (
        "https://github.com/googlefonts/noto-fonts/raw/main/hinted/ttf/"
        "NotoSansDevanagari/NotoSansDevanagari-Bold.ttf"
    ),
    "NotoSansArabic-Bold.ttf": (
        "https://github.com/googlefonts/noto-fonts/raw/main/hinted/ttf/"
        "NotoSansArabic/NotoSansArabic-Bold.ttf"
    ),
    "NotoSans-Bold.ttf": (
        "https://github.com/googlefonts/noto-fonts/raw/main/hinted/ttf/"
        "NotoSans/NotoSans-Bold.ttf"
    ),
}

def ensure_fonts() -> dict:
    track_used("font_downloader_worker5.py")
    resolved = {}
    for filename, url in FONT_URLS.items():
        target = FONTS_DIR / filename
        if not target.exists() or target.stat().st_size < 1000:
            try:
                urllib.request.urlretrieve(url, target)
            except Exception:
                pass
        resolved[filename] = str(target) if target.exists() and target.stat().st_size > 0 else ""
    return resolved
