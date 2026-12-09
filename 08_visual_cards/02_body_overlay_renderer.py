from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from 05_languages.02_arabic_colors import ARABIC_COLORS
from 05_languages.08_hindi_colors import HINDI_COLORS
from 05_languages.05_english_colors import ENGLISH_COLORS


def render_trilingual_overlay(out_png: Path, width: int, height: int, ar_txt: str, hi_txt: str, en_txt: str, idx: int) -> str:
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default()
    y_base = int(height * 0.56)
    for row_idx, (txt, palette) in enumerate(((ar_txt, ARABIC_COLORS), (hi_txt, HINDI_COLORS), (en_txt, ENGLISH_COLORS))):
        if txt:
            color = palette[idx % len(palette)]
            draw.text((110, y_base + row_idx * 90), txt, font=font, fill=color)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png, "PNG")
    return str(out_png)
