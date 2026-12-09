import random
from PIL import Image, ImageDraw, ImageFont
from config9.paths3 import TEMP_DIR, track_used
from font_downloader_worker5 import ensure_fonts

CTA_STYLES = [
    {"bg": (18, 18, 28), "btn": (255, 46, 147), "label": "सवाब की नीयत से शेयर करें"},
    {"bg": (10, 24, 36), "btn": (245, 183, 0), "label": "FOLLOW FOR DAILY HADITH"},
    {"bg": (22, 14, 30), "btn": (92, 225, 230), "label": "SUBSCRIBE AND LIKE"},
]

def build_dynamic_cta_card(prefix: str, script: dict) -> str:
    track_used("cta_3_to_5sec10/cta_maker_worker4.py")
    style = random.choice(CTA_STYLES)
    fonts = ensure_fonts()
    canvas = Image.new("RGB", (1080, 1920), style["bg"])
    draw = ImageDraw.Draw(canvas)

    draw.rounded_rectangle([160, 840, 920, 1040], radius=45, fill=style["btn"])
    f_hi = (
        ImageFont.truetype(fonts["NotoSansDevanagari-Bold.ttf"], 48)
        if fonts.get("NotoSansDevanagari-Bold.ttf")
        else ImageFont.load_default()
    )
    f_en = (
        ImageFont.truetype(fonts["NotoSans-Bold.ttf"], 42)
        if fonts.get("NotoSans-Bold.ttf")
        else ImageFont.load_default()
    )

    draw.text((540, 720), "Sawaj Studio", fill=(255, 255, 255), font=f_en, anchor="mm")
    draw.text((540, 940), style["label"], fill=(15, 15, 20), font=f_hi, anchor="mm")

    out_path = TEMP_DIR / f"{prefix}_cta.png"
    canvas.save(out_path)
    return str(out_path)
