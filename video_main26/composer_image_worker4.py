from PIL import Image, ImageDraw, ImageFont
from config9.paths3 import TEMP_DIR, track_used
from font_downloader_worker5 import ensure_fonts
from arabic7.arabic_colors3 import ARABIC_COLOR
from hindi16.hindi_colors3 import HINDI_COLOR
from english13.english_colors3 import ENGLISH_COLOR

def render_three_lang_overlay(prefix: str, idx: int, seg: dict) -> str:
    # Renders transparent 1080x1920 PNG with 3-language pill badges
    track_used("video_main26/composer_image_worker4.py")
    fonts = ensure_fonts()
    canvas = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    f_ar = (
        ImageFont.truetype(fonts["NotoSansArabic-Bold.ttf"], 52)
        if fonts.get("NotoSansArabic-Bold.ttf")
        else ImageFont.load_default()
    )
    f_hi = (
        ImageFont.truetype(fonts["NotoSansDevanagari-Bold.ttf"], 46)
        if fonts.get("NotoSansDevanagari-Bold.ttf")
        else ImageFont.load_default()
    )
    f_en = (
        ImageFont.truetype(fonts["NotoSans-Bold.ttf"], 42)
        if fonts.get("NotoSans-Bold.ttf")
        else ImageFont.load_default()
    )

    rows = [
        ("ar", seg.get("ar", ""), (74, 222, 128, 255), ARABIC_COLOR, f_ar, 980),
        ("hi", seg.get("hi", ""), (255, 46, 147, 255), HINDI_COLOR, f_hi, 1105),
        ("en", seg.get("en", ""), (245, 183, 0, 255), ENGLISH_COLOR, f_en, 1230),
    ]

    x_left = 85
    for _lang, txt, dot_rgba, txt_color, font_obj, y_pos in rows:
        if not txt:
            continue
        bbox = draw.textbbox((0, 0), txt, font=font_obj)
        tw = min(bbox[2] - bbox[0], 840)
        th = bbox[3] - bbox[1]
        pill_w = tw + 110
        pill_h = max(th + 36, 86)

        draw.rounded_rectangle(
            [x_left, y_pos, x_left + pill_w, y_pos + pill_h],
            radius=22,
            fill=(12, 14, 20, 195),
            outline=(255, 255, 255, 35),
            width=2,
        )
        cy = y_pos + pill_h // 2
        cx = x_left + 38
        draw.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=dot_rgba)
        draw.text((x_left + 72, cy), txt, fill=txt_color, font=font_obj, anchor="lm")

    out_path = TEMP_DIR / f"{prefix}_overlay_{idx}.png"
    canvas.save(out_path)
    return str(out_path)
