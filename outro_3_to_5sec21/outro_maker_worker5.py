import random
from PIL import Image, ImageDraw, ImageFont
from config9.paths3 import TEMP_DIR, track_used
from font_downloader_worker5 import ensure_fonts

OUTRO_STYLES = [
    {"bg": (15, 23, 42), "ring": (245, 183, 0), "title": "जज़ाकल्लाह ख़ैर"},
    {"bg": (28, 12, 32), "ring": (92, 225, 230), "title": "अल्लाह हाफ़िज़"},
    {"bg": (12, 26, 20), "ring": (255, 46, 147), "title": "दुआओं में याद रखें"},
]

def build_dynamic_outro_card(prefix: str, script: dict) -> str:
    track_used("outro_3_to_5sec21/outro_maker_worker5.py")
    style = random.choice(OUTRO_STYLES)
    fonts = ensure_fonts()
    canvas = Image.new("RGB", (1080, 1920), style["bg"])
    draw = ImageDraw.Draw(canvas)

    radius = random.choice([320, 380, 420])
    draw.ellipse([540 - radius, 960 - radius, 540 + radius, 960 + radius], outline=style["ring"], width=8)

    f_hi = (
        ImageFont.truetype(fonts["NotoSansDevanagari-Bold.ttf"], 62)
        if fonts.get("NotoSansDevanagari-Bold.ttf")
        else ImageFont.load_default()
    )
    f_en = (
        ImageFont.truetype(fonts["NotoSans-Bold.ttf"], 40)
        if fonts.get("NotoSans-Bold.ttf")
        else ImageFont.load_default()
    )

    draw.text((540, 860), style["title"], fill=style["ring"], font=f_hi, anchor="mm")
    draw.text((540, 1020), "May Allah accept our good deeds", fill=(235, 240, 245), font=f_en, anchor="mm")

    out_path = TEMP_DIR / f"{prefix}_outro.png"
    canvas.save(out_path)
    return str(out_path)
