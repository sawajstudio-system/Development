from PIL import Image, ImageDraw, ImageFont
from config9.paths3 import TEMP_DIR, track_used
from font_downloader_worker5 import ensure_fonts
from arabic7.arabic_colors3 import ARABIC_COLOR
from hindi16.hindi_colors3 import HINDI_COLOR
from english13.english_colors3 import ENGLISH_COLOR

def _wrap_text(draw: ImageDraw.ImageDraw, text: str, font_obj: ImageFont.ImageFont, max_w: int) -> list:
    words = text.split()
    if not words:
        return [text]
    lines = []
    cur = words[0]
    for word in words[1:]:
        test_line = f"{cur} {word}"
        bbox = draw.textbbox((0, 0), test_line, font=font_obj)
        if (bbox[2] - bbox[0]) <= max_w:
            cur = test_line
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    return lines

def render_three_lang_overlay(prefix: str, idx: int, seg: dict) -> str:
    track_used("video_main26/composer_image_worker4.py")
    fonts = ensure_fonts()
    canvas = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    f_ar = (
        ImageFont.truetype(fonts["NotoSansArabic-Bold.ttf"], 48)
        if fonts.get("NotoSansArabic-Bold.ttf")
        else ImageFont.load_default()
    )
    f_hi = (
        ImageFont.truetype(fonts["NotoSansDevanagari-Bold.ttf"], 42)
        if fonts.get("NotoSansDevanagari-Bold.ttf")
        else ImageFont.load_default()
    )
    f_en = (
        ImageFont.truetype(fonts["NotoSans-Bold.ttf"], 38)
        if fonts.get("NotoSans-Bold.ttf")
        else ImageFont.load_default()
    )

    rows = [
        ("ar", seg.get("ar", ""), (74, 222, 128, 255), ARABIC_COLOR, f_ar),
        ("hi", seg.get("hi", ""), (255, 46, 147, 255), HINDI_COLOR, f_hi),
        ("en", seg.get("en", ""), (245, 183, 0, 255), ENGLISH_COLOR, f_en),
    ]

    x_left = 70
    max_text_w = 810
    y_cur = 920

    for _lang, txt, dot_rgba, txt_color, font_obj in rows:
        clean_txt = " ".join((txt or "").split())
        if not clean_txt:
            continue
        lines = _wrap_text(draw, clean_txt, font_obj, max_text_w)
        line_heights = []
        line_widths = []
        for ln in lines:
            b = draw.textbbox((0, 0), ln, font=font_obj)
            line_widths.append(max(b[2] - b[0], 1))
            line_heights.append(max(b[3] - b[1], 36))

        line_gap = 10
        total_txt_h = sum(line_heights) + line_gap * max(len(lines) - 1, 0)
        pill_w = min(max(line_widths) + 120, 940)
        pill_h = max(total_txt_h + 34, 84)

        draw.rounded_rectangle(
            [x_left, y_cur, x_left + pill_w, y_cur + pill_h],
            radius=24,
            fill=(12, 14, 20, 205),
            outline=(255, 255, 255, 40),
            width=2,
        )

        cx = x_left + 38
        cy = y_cur + pill_h // 2
        draw.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=dot_rgba)

        ty = y_cur + (pill_h - total_txt_h) // 2
        for ln, lh in zip(lines, line_heights):
            draw.text((x_left + 72, ty), ln, fill=txt_color, font=font_obj, anchor="lt")
            ty += lh + line_gap

        y_cur += pill_h + 18

    out_path = TEMP_DIR / f"{prefix}_overlay_{idx}.png"
    canvas.save(out_path)
    return str(out_path)
