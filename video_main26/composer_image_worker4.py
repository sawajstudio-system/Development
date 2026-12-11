import os
from PIL import Image, ImageDraw, ImageFont
from config9.paths3 import TEMP_DIR, track_used
from arabic7.arabic_colors3 import ARABIC_COLOR
from hindi16.hindi_colors3 import HINDI_COLOR
from english13.english_colors3 import ENGLISH_COLOR

def render_three_lang_overlay(prefix: str, idx: int, seg: dict) -> str:
    track_used("video_main26/composer_image_worker4.py")
    canvas = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    f_ar = ImageFont.truetype("fonts/NotoNaskhArabic-Bold.ttf", 64) if os.path.exists("fonts/NotoNaskhArabic-Bold.ttf") else ImageFont.load_default()
    f_hi = ImageFont.truetype("fonts/NotoSansDevanagari-Bold.ttf", 56) if os.path.exists("fonts/NotoSansDevanagari-Bold.ttf") else ImageFont.load_default()
    f_en = ImageFont.truetype("fonts/Montserrat-Bold.ttf", 48) if os.path.exists("fonts/Montserrat-Bold.ttf") else ImageFont.load_default()

    ar_w = " ".join((seg.get("ar") or "").split()[:2])
    hi_w = " ".join((seg.get("hi") or "").split()[:2])
    en_w = " ".join((seg.get("en") or "").split()[:2])

    if ar_w:
        draw.text((540, 860), ar_w, fill=ARABIC_COLOR, font=f_ar, anchor="mm")
    if hi_w:
        draw.text((540, 975), hi_w, fill=HINDI_COLOR, font=f_hi, anchor="mm")
    if en_w:
        draw.text((540, 1085), en_w, fill=ENGLISH_COLOR, font=f_en, anchor="mm")

    out_path = TEMP_DIR / f"{prefix}_overlay_{idx}.png"
    canvas.save(out_path)
    return str(out_path)
