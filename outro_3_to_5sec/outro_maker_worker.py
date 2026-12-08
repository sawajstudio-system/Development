from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from config.paths import ENGLISH_DIR, track_used
from outro_3_to_5sec.outro_ai_worker import get_outro_config

def create_outro_png(out_path: str, width: int = 1080, height: int = 1920) -> str:
    track_used("outro_3_to_5sec/outro_maker_worker.py")
    cfg = get_outro_config()
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    scale = min(width, height) / 1080.0
    p = ENGLISH_DIR / "Montserrat-Bold.ttf"
    fnt = ImageFont.truetype(str(p), int(44 * scale)) if p.exists() else ImageFont.load_default()
    draw.text((width // 2, int(height * 0.80)), cfg["headline"], font=fnt, fill="#FFFFFF", anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0, 230))
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "PNG")
    return out_path
