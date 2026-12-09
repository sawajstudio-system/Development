import random
from PIL import Image, ImageDraw, ImageFont
from config9.paths3 import TEMP_DIR, track_used
from font_downloader_worker5 import ensure_fonts

INTRO_STYLES = [
    {"bg": (12, 18, 34), "accent": (92, 225, 230), "tag": "ISLAMIC WISDOM"},
    {"bg": (24, 14, 38), "accent": (255, 46, 147), "tag": "DAILY HADITH"},
    {"bg": (10, 28, 24), "accent": (245, 183, 0), "tag": "SAWAJ STUDIO"},
    {"bg": (30, 16, 16), "accent": (56, 189, 248), "tag": "QURAN AND SUNNAH"},
]

def build_dynamic_intro_card(prefix: str, script: dict, hijri: str) -> str:
    track_used("intro_3_to_5sec17/intro_maker_worker4.py")
    style = random.choice(INTRO_STYLES)
    fonts = ensure_fonts()
    canvas = Image.new("RGB", (1080, 1920), style["bg"])
    draw = ImageDraw.Draw(canvas)

    pad = random.choice([50, 70, 90])
    draw.rectangle([pad, pad, 1080 - pad, 1920 - pad], outline=style["accent"], width=6)

    f_ar = (
        ImageFont.truetype(fonts["NotoSansArabic-Bold.ttf"], 64)
        if fonts.get("NotoSansArabic-Bold.ttf")
        else ImageFont.load_default()
    )
    f_hi = (
        ImageFont.truetype(fonts["NotoSansDevanagari-Bold.ttf"], 54)
        if fonts.get("NotoSansDevanagari-Bold.ttf")
        else ImageFont.load_default()
    )
    f_en = (
        ImageFont.truetype(fonts["NotoSans-Bold.ttf"], 42)
        if fonts.get("NotoSans-Bold.ttf")
        else ImageFont.load_default()
    )

    draw.text((540, 560), style["tag"], fill=style["accent"], font=f_en, anchor="mm")
    draw.text((540, 760), script.get("intro_ar", "بِسْمِ اللَّهِ"), fill=(255, 255, 255), font=f_ar, anchor="mm")
    draw.text((540, 940), script.get("intro_hi", "आज की हदीस"), fill=(255, 120, 190), font=f_hi, anchor="mm")
    draw.text((540, 1100), script.get("intro_en", "Daily Reflection"), fill=(245, 183, 0), font=f_en, anchor="mm")
    draw.text((540, 1320), hijri, fill=(180, 190, 210), font=f_en, anchor="mm")

    out_path = TEMP_DIR / f"{prefix}_intro.png"
    canvas.save(out_path)
    return str(out_path)
