from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from 08_visual_cards.03_cta_text_generator import build_cta_text


def render_cta_card(out_png: Path, width: int = 1080, height: int = 1920) -> str:
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default()
    draw.text((width // 2, int(height * 0.65)), build_cta_text(), font=font, fill="#FFD700", anchor="mm")
    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png, "PNG")
    return str(out_png)
