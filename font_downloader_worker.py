import urllib.request
from config.paths import ARABIC_DIR, ENGLISH_DIR, HINDI_DIR, track_used

ARABIC_FONTS = {
    "Amiri-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/amiri/Amiri-Bold.ttf",
    "Amiri-Regular.ttf": "https://github.com/google/fonts/raw/main/ofl/amiri/Amiri-Regular.ttf",
    "ArefRuqaa-Regular.ttf": "https://github.com/google/fonts/raw/main/ofl/arefruqaa/ArefRuqaa-Regular.ttf",
    "NotoNaskhArabic-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/notonaskharabic/NotoNaskhArabic%5Bwght%5D.ttf",
    "NotoNaskhArabic-Regular.ttf": "https://github.com/google/fonts/raw/main/ofl/notonaskharabic/NotoNaskhArabic%5Bwght%5D.ttf",
    "ScheherazadeNew-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/scheherazadenew/ScheherazadeNew-Bold.ttf",
    "ScheherazadeNew-Regular.ttf": "https://github.com/google/fonts/raw/main/ofl/scheherazadenew/ScheherazadeNew-Regular.ttf",
}

ENGLISH_FONTS = {
    "Cairo-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/cairo/Cairo%5Bslnt%2Cwght%5D.ttf",
    "DMSans-Medium.ttf": "https://github.com/google/fonts/raw/main/ofl/dmsans/DMSans%5Bopsz%2Cwght%5D.ttf",
    "Inter-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/inter/Inter%5Bopsz%2Cwght%5D.ttf",
    "Inter-Regular.ttf": "https://github.com/google/fonts/raw/main/ofl/inter/Inter%5Bopsz%2Cwght%5D.ttf",
    "Lora-Regular.ttf": "https://github.com/google/fonts/raw/main/ofl/lora/Lora%5Bwght%5D.ttf",
    "Montserrat-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/montserrat/Montserrat%5Bwght%5D.ttf",
}

HINDI_FONTS = {
    "NotoSansDevanagari-Bold.ttf": "https://github.com/google/fonts/raw/main/ofl/notosansdevanagari/NotoSansDevanagari%5Bwght%5D.ttf",
    "AnekDevanagari-Medium.ttf": "https://github.com/google/fonts/raw/main/ofl/anekdevanagari/AnekDevanagari%5Bwdth%2Cwght%5D.ttf",
    "Gotu-Regular.ttf": "https://github.com/google/fonts/raw/main/ofl/gotu/Gotu-Regular.ttf",
}

def download_all_fonts():
    track_used("font_downloader_worker.py")
    ARABIC_DIR.mkdir(parents=True, exist_ok=True)
    ENGLISH_DIR.mkdir(parents=True, exist_ok=True)
    HINDI_DIR.mkdir(parents=True, exist_ok=True)
    for folder, mapping in [(ARABIC_DIR, ARABIC_FONTS), (ENGLISH_DIR, ENGLISH_FONTS), (HINDI_DIR, HINDI_FONTS)]:
        for fname, url in mapping.items():
            dest = folder / fname
            if not dest.exists() or dest.stat().st_size < 1000:
                try:
                    urllib.request.urlretrieve(url, dest)
                except Exception:
                    pass
            if dest.exists() and dest.stat().st_size > 1000:
                track_used(f"{folder.name}/{fname}")
