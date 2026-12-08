from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from config.paths import ARABIC_DIR, ENGLISH_DIR, track_used
from intro_3_to_5sec.intro_ai_worker import build_intro_metadata
from intro_3_to_5sec.palette import pick_intro_theme

def _load_font(candidates: list[str], size: int):
    for folder in (ENGLISH_DIR, ARABIC_DIR):
        for name in candidates:
            p = folder / name
            if p.exists():
                try:
                    return ImageFont.truetype(str(p), size)
                except Exception:
                    continue
    return ImageFont.load_default()

def create_intro_png(out_path: str, width: int = 1080, height: int = 1920, hadith=None, hijri_str=None) -> str:
    track_used("intro_3_to_5sec/intro_maker_worker.py")
    meta = build_intro_metadata(hadith=hadith, hijri_str=hijri_str)
    theme = pick_intro_theme()
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    scale = min(width, height) / 1080.0
    cx, cy = width // 2, height // 2
    f1 = _load_font(["Montserrat-Bold.ttf", "Inter-Bold.ttf"], int(64 * scale))
    f2 = _load_font(["Lora-Regular.ttf", "Inter-Regular.ttf"], int(38 * scale))
    draw.text((cx, cy - int(120 * scale)), meta["studio_name"], font=f1, fill=theme["studio_color"], anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0, 220))
    draw.text((cx, cy - int(30 * scale)), meta["islamic_date"], font=f2, fill=theme["date_color"], anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0, 220))
    draw.text((cx, cy + int(50 * scale)), meta["hadis_name"], font=f1, fill=theme["name_color"], anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0, 220))
    draw.text((cx, cy + int(130 * scale)), meta["hadis_number"], font=f2, fill=theme["num_color"], anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0, 220))
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "PNG")
    return out_path
