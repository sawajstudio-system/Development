from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from config.paths import ENGLISH_DIR, track_used
from cta_3_to_5sec.cta_ai_worker import get_cta_config

def create_cta_png(out_path: str, width: int = 1080, height: int = 1920) -> str:
    track_used("cta_3_to_5sec/cta_maker_worker.py")
    cfg = get_cta_config()
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    scale = min(width, height) / 1080.0
    p = ENGLISH_DIR / "Montserrat-Bold.ttf"
    f_head = ImageFont.truetype(str(p), int(42 * scale)) if p.exists() else ImageFont.load_default()
    f_btn = ImageFont.truetype(str(p), int(30 * scale)) if p.exists() else ImageFont.load_default()

    cx = width // 2
    cy = int(height * 0.72)
    draw.text((cx, cy - int(70 * scale)), cfg["headline"], font=f_head, fill="#FFD700", anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0, 230))

    btns = cfg["buttons"]
    btn_w = int(210 * scale)
    btn_h = int(58 * scale)
    gap = int(20 * scale)
    total_w = len(btns) * btn_w + max(0, len(btns) - 1) * gap
    start_x = max(int(30 * scale), (width - total_w) // 2)

    for i, b in enumerate(btns):
        x0 = start_x + i * (btn_w + gap)
        y0 = cy
        x1 = x0 + btn_w
        y1 = y0 + btn_h
        draw.rounded_rectangle([x0, y0, x1, y1], radius=int(16 * scale), fill=(15, 23, 42, 210), outline=b.get("color", "#FFD700"), width=3)
        draw.text(((x0 + x1) // 2, (y0 + y1) // 2), str(b.get("label", "")), font=f_btn, fill=b.get("color", "#FFFFFF"), anchor="mm")

    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "PNG")
    return out_path
