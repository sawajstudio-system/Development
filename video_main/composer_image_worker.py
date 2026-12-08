from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from config.paths import ARABIC_DIR, ENGLISH_DIR, HINDI_DIR, track_used
from arabic.arabic import FONT_CANDIDATES as AR_FONTS
from english.english import FONT_CANDIDATES as EN_FONTS
from hindi.hindi import FONT_CANDIDATES as HI_FONTS
from arabic.arabic_colors import ARABIC_COLORS

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
except Exception:
    arabic_reshaper = None
    get_display = None

def _shape_arabic(txt: str) -> str:
    if not txt:
        return ""
    if arabic_reshaper and get_display:
        try:
            return get_display(arabic_reshaper.reshape(txt))
        except Exception:
            return txt
    return txt

def _font_from_dir(folder: Path, candidates: list[str], size: int):
    for name in candidates:
        p = folder / name
        if p.exists():
            try:
                return ImageFont.truetype(str(p), size)
            except Exception:
                continue
    return ImageFont.load_default()

def _draw_pill_line(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, dot_color: str, text_color: str, font, scale: float):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = max(10, bbox[2] - bbox[0])
    th = max(10, bbox[3] - bbox[1])
    dot_r = int(11 * scale)
    pad_x = int(20 * scale)
    pad_y = int(12 * scale)
    gap_dot = int(16 * scale)

    pill_w = pad_x + dot_r * 2 + gap_dot + tw + pad_x
    pill_h = max(int(64 * scale), th + pad_y * 2)
    x0, y0 = x, y - pill_h // 2
    x1, y1 = x0 + pill_w, y0 + pill_h

    draw.rounded_rectangle([x0, y0, x1, y1], radius=int(18 * scale), fill=(12, 16, 22, 175))
    dot_cx = x0 + pad_x + dot_r
    dot_cy = y0 + pill_h // 2
    draw.ellipse([dot_cx - dot_r, dot_cy - dot_r, dot_cx + dot_r, dot_cy + dot_r], fill=dot_color)

    tx = dot_cx + dot_r + gap_dot - bbox[0]
    ty = y0 + (pill_h - th) // 2 - bbox[1]
    draw.text((tx, ty), text, font=font, fill=text_color, stroke_width=1, stroke_fill=(0, 0, 0, 220))

def render_caption_frame(out_png: Path, width: int, height: int, row: dict, idx: int, lang_mode: str = "trilingual"):
    track_used("video_main/composer_image_worker.py")
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    scale = min(width, height) / 1080.0
    pad_x = int(64 * scale)
    start_y = int(height * 0.50) if height > width else int(height * 0.34)
    gap = int(102 * scale)

    lines = []
    if row.get("ar"):
        lines.append((_shape_arabic(row["ar"]), ARABIC_COLORS[idx % len(ARABIC_COLORS)], "#FFF8E7", _font_from_dir(ARABIC_DIR, AR_FONTS, int(44 * scale))))
    if row.get("hi"):
        lines.append((row["hi"], "#FF4DA6", "#FFF8E7", _font_from_dir(HINDI_DIR, HI_FONTS, int(42 * scale))))
    if row.get("en"):
        lines.append((row["en"], "#FACC15", "#F3F4F6", _font_from_dir(ENGLISH_DIR, EN_FONTS, int(36 * scale))))

    for r_i, (txt, dot_col, txt_col, fnt) in enumerate(lines):
        yc = start_y + r_i * gap
        _draw_pill_line(draw, pad_x, yc, txt, dot_col, txt_col, fnt, scale)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png, "PNG")

def render_bilingual_frame(out_png: Path, width: int, height: int, ar_w: str, en_w: str, idx: int):
    render_caption_frame(out_png, width, height, {"ar": ar_w, "en": en_w, "hi": ""}, idx, lang_mode="trilingual")
