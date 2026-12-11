import os
import random
import subprocess
import requests
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from config9.paths3 import TEMP_DIR, track_used

def _build_dynamic_outro(logo_path: str) -> str:
    layouts = [
        {
            "bg": (9, 14, 28),
            "glow": (0, 210, 255),
            "accent": (255, 215, 75),
            "text": (255, 255, 255),
            "hi": random.choice(["जज़ाकल्लाह ख़ैर", "अल्लाह आपको बरकत दे", "नेक अमल जारी रखें"]),
            "en": random.choice(["JAZAKALLAH KHAIR", "MAY ALLAH BLESS YOU", "KEEP GROWING IN FAITH"]),
            "style": "double_ring",
        },
        {
            "bg": (22, 11, 34),
            "glow": (255, 70, 150),
            "accent": (90, 245, 220),
            "text": (255, 248, 252),
            "hi": random.choice(["दुआओं में याद रखें", "हक़ और सब्र के साथ", "रोज़ाना नया पैग़ाम"]),
            "en": random.choice(["REMEMBER IN DUA", "TRUTH & PATIENCE", "DAILY WISDOM"]),
            "style": "corner_frame",
        },
        {
            "bg": (7, 25, 20),
            "glow": (55, 255, 170),
            "accent": (255, 220, 95),
            "text": (245, 255, 250),
            "hi": random.choice(["अल्लाह हिदायत और नूर दे", "सच्चाई की राह पर चलें", "ख़ैर फैलाते रहें"]),
            "en": random.choice(["GUIDANCE & LIGHT", "PATH OF TRUTH", "SHARE THE KHAIR"]),
            "style": "center_arc",
        },
    ]
    cfg = random.choice(layouts)
    font_en = random.choice(["fonts/Montserrat-Bold.ttf", "fonts/Oswald-Bold.ttf", "fonts/Cairo-Bold.ttf"])
    font_hi = random.choice(["fonts/NotoSansDevanagari-Bold.ttf", "fonts/Mukta-Bold.ttf"])

    img = Image.new("RGBA", (1080, 1920), cfg["bg"] + (255,))
    glow_layer = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer)
    gx = random.choice([340, 540, 740])
    gy = random.choice([780, 960, 1120])
    gd.ellipse([gx - 420, gy - 420, gx + 420, gy + 420], fill=cfg["glow"] + (70,))
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(135))
    img = Image.alpha_composite(img, glow_layer)

    draw = ImageDraw.Draw(img)
    if cfg["style"] == "double_ring":
        draw.ellipse([150, 570, 930, 1350], outline=cfg["accent"] + (160,), width=5)
        draw.ellipse([180, 600, 900, 1320], outline=cfg["glow"] + (110,), width=2)
    elif cfg["style"] == "corner_frame":
        draw.rounded_rectangle([90, 540, 990, 1380], radius=48, outline=cfg["accent"] + (180,), width=4)
    else:
        draw.arc([160, 580, 920, 1340], start=20, end=340, fill=cfg["accent"] + (200,), width=6)

    try:
        f_hi = ImageFont.truetype(font_hi, 58)
        f_en = ImageFont.truetype(font_en, 74)
        f_brand = ImageFont.truetype(font_en, 40)
    except Exception:
        f_hi = f_en = f_brand = ImageFont.load_default()

    if logo_path and os.path.exists(logo_path):
        try:
            lg = Image.open(logo_path).convert("RGBA")
            lg.thumbnail((185, 185))
            img.alpha_composite(lg, ((1080 - lg.width) // 2, 645))
        except Exception:
            pass

    draw.text((540, 910), cfg["hi"], font=f_hi, fill=cfg["accent"], anchor="mm")
    draw.text((540, 1025), cfg["en"], font=f_en, fill=cfg["text"], anchor="mm")
    draw.text((540, 1145), "SAWAJ STUDIO • AUTOMATIC HADITH BOT", font=f_brand, fill=(210, 220, 235), anchor="mm")

    out_p = TEMP_DIR / f"outro_{random.randint(1000, 9999)}.png"
    img.convert("RGB").save(out_p, quality=95)
    return str(out_p)

def _build_dynamic_cta(logo_path: str) -> str:
    cta_presets = [
        {
            "bg": (12, 16, 30),
            "glow": (255, 195, 45),
            "btn": (255, 195, 45),
            "btn_txt": (15, 18, 28),
            "top_hi": "इस हदीस को आगे शेयर करें",
            "cta_txt": random.choice(["SUBSCRIBE • LIKE • SHARE", "FOLLOW FOR DAILY HADITH", "JOIN THE KHAIR JOURNEY"]),
        },
        {
            "bg": (24, 12, 34),
            "glow": (0, 225, 255),
            "btn": (0, 225, 255),
            "btn_txt": (10, 15, 25),
            "top_hi": "रोज़ाना सही हदीस और क़ुरआन",
            "cta_txt": random.choice(["SUBSCRIBE NOW", "SHARE WITH LOVED ONES", "STAY CONNECTED"]),
        },
        {
            "bg": (8, 24, 22),
            "glow": (255, 95, 155),
            "btn": (255, 95, 155),
            "btn_txt": (255, 255, 255),
            "top_hi": "सवाब की नीयत से पहुँचाएँ",
            "cta_txt": random.choice(["LIKE & SUBSCRIBE", "SHARE THE MESSAGE", "DAILY ISLAMIC BOT"]),
        },
    ]
    preset = random.choice(cta_presets)
    font_en = random.choice(["fonts/Montserrat-Bold.ttf", "fonts/Oswald-Bold.ttf", "fonts/Cairo-Bold.ttf"])
    font_hi = random.choice(["fonts/NotoSansDevanagari-Bold.ttf", "fonts/Mukta-Bold.ttf"])

    img = Image.new("RGBA", (1080, 1920), preset["bg"] + (255,))
    glow_l = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_l)
    gd.ellipse([160, 580, 920, 1340], fill=preset["glow"] + (65,))
    glow_l = glow_l.filter(ImageFilter.GaussianBlur(130))
    img = Image.alpha_composite(img, glow_l)

    draw = ImageDraw.Draw(img)
    try:
        f_hi = ImageFont.truetype(font_hi, 54)
        f_btn = ImageFont.truetype(font_en, 46)
        f_sub = ImageFont.truetype(font_en, 38)
    except Exception:
        f_hi = f_btn = f_sub = ImageFont.load_default()

    draw.rounded_rectangle([120, 700, 960, 1220], radius=44, fill=(14, 18, 28, 220), outline=preset["glow"] + (220,), width=4)
    draw.text((540, 815), preset["top_hi"], font=f_hi, fill=(255, 255, 255), anchor="mm")
    draw.rounded_rectangle([185, 905, 895, 1025], radius=30, fill=preset["btn"] + (255,))
    draw.text((540, 965), preset["cta_txt"], font=f_btn, fill=preset["btn_txt"], anchor="mm")
    draw.text((540, 1125), "@SawajStudio", font=f_sub, fill=preset["glow"], anchor="mm")

    out_p = TEMP_DIR / f"cta_{random.randint(1000, 9999)}.png"
    img.convert("RGB").save(out_p, quality=95)
    return str(out_p)

def _build_dynamic_intro(logo_path: str) -> str:
    intro_presets = [
        {"bg": (9, 14, 28), "glow": (0, 215, 255), "accent": (255, 215, 75), "tag": "AUTHENTIC HADITH & QURAN"},
        {"bg": (22, 11, 34), "glow": (255, 80, 160), "accent": (90, 245, 220), "tag": "DAILY SPIRITUAL WISDOM"},
        {"bg": (7, 25, 20), "glow": (55, 255, 170), "accent": (255, 220, 95), "tag": "PURE ISLAMIC GUIDANCE"},
    ]
    p = random.choice(intro_presets)
    font_en = random.choice(["fonts/Montserrat-Bold.ttf", "fonts/Oswald-Bold.ttf", "fonts/Cairo-Bold.ttf"])
    font_hi = random.choice(["fonts/NotoSansDevanagari-Bold.ttf", "fonts/Mukta-Bold.ttf"])

    img = Image.new("RGBA", (1080, 1920), p["bg"] + (255,))
    glow_l = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_l)
    gd.ellipse([140, 540, 940, 1340], fill=p["glow"] + (70,))
    glow_l = glow_l.filter(ImageFilter.GaussianBlur(130))
    img = Image.alpha_composite(img, glow_l)

    draw = ImageDraw.Draw(img)
    try:
        f_big = ImageFont.truetype(font_en, 84)
        f_hi = ImageFont.truetype(font_hi, 52)
        f_en = ImageFont.truetype(font_en, 38)
    except Exception:
        f_big = f_hi = f_en = ImageFont.load_default()

    if logo_path and os.path.exists(logo_path):
        try:
            lg = Image.open(logo_path).convert("RGBA")
            lg.thumbnail((270, 270))
            img.alpha_composite(lg, ((1080 - lg.width) // 2, 520))
        except Exception:
            pass

    draw.text((540, 895), "SAWAJ STUDIO", font=f_big, fill=(255, 255, 255), anchor="mm")
    draw.text((540, 1005), "असली हदीस • पाक पैग़ाम", font=f_hi, fill=p["accent"], anchor="mm")
    draw.text((540, 1110), p["tag"], font=f_en, fill=p["glow"], anchor="mm")

    out_p = TEMP_DIR / f"intro_{random.randint(1000, 9999)}.png"
    img.convert("RGB").save(out_p, quality=95)
    return str(out_p)

def render_video(stock_vids: list, voice_path: str, ass_file: str, total_dur: float, mode: str) -> str:
    track_used("engine12/step6_render.py")
    target_counts = {"story": 2, "short": 4, "long": 8}
    wanted = target_counts.get((mode or "story").lower(), 2)
    clips = list(stock_vids or [])
    if not clips:
        fb = TEMP_DIR / "render_fallback.mp4"
        subprocess.run(
            ["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x0b132b:s=1080x1920:r=30:d=10", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(fb)],
            check=True,
        )
        clips = [str(fb)]
    while len(clips) < wanted:
        clips.append(clips[len(clips) % len(clips)])
    clips = clips[:wanted]

    logo_path = "logo19/logo_transparent.png" if os.path.exists("logo19/logo_transparent.png") else ("logo19/logo.png" if os.path.exists("logo19/logo.png") else "")

    intro_img = _build_dynamic_intro(logo_path)
    outro_img = _build_dynamic_outro(logo_path)
    cta_img = _build_dynamic_cta(logo_path)

    bgm_path = TEMP_DIR / "bgm.mp3"
    has_bgm = False
    try:
        r = requests.get("https://github.com/rafaelreis-hotmart/Audio-Sample-files/raw/master/sample.mp3", timeout=25)
        if r.status_code == 200 and len(r.content) > 1024:
            bgm_path.write_bytes(r.content)
            has_bgm = True
    except Exception:
        has_bgm = False

    intro_sec = 3.0
    outro_sec = 3.0
    cta_sec = 3.0
    main_sec = max(6.0, float(total_dur) - intro_sec)
    per_clip = max(2.0, main_sec / len(clips))

    inputs = ["-loop", "1", "-t", str(intro_sec), "-i", intro_img]
    for c in clips:
        inputs.extend(["-stream_loop", "-1", "-i", c])
    inputs.extend([
        "-loop", "1", "-t", str(outro_sec), "-i", outro_img,
        "-loop", "1", "-t", str(cta_sec), "-i", cta_img,
        "-i", voice_path,
    ])
    idx_cursor = 1 + len(clips) + 2
    voice_idx = idx_cursor
    idx_cursor += 1

    bgm_idx = None
    if has_bgm:
        inputs.extend(["-stream_loop", "-1", "-i", str(bgm_path)])
        bgm_idx = idx_cursor
        idx_cursor += 1

    wm_idx = None
    if logo_path:
        inputs.extend(["-i", logo_path])
        wm_idx = idx_cursor

    filters = [
        "[0:v]scale=1080:1920,zoompan=z='min(zoom+0.0015,1.35)':d=90:s=1080x1920:fps=30,setsar=1,fade=t=in:st=0:d=0.6,fade=t=out:st=2.4:d=0.6[v_intro]"
    ]
    concat_chain = "[v_intro]"
    for i in range(len(clips)):
        filters.append(
            f"[{1 + i}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1,trim=duration={per_clip},setpts=PTS-STARTPTS[v_c{i}]"
        )
        concat_chain += f"[v_c{i}]"

    outro_in = 1 + len(clips)
    cta_in = 2 + len(clips)
    filters.append(f"[{outro_in}:v]scale=1080:1920,zoompan=z='min(zoom+0.0012,1.25)':d=90:s=1080x1920:fps=30,setsar=1,fade=t=in:st=0:d=0.5,fade=t=out:st=2.5:d=0.5[v_outro]")
    filters.append(f"[{cta_in}:v]scale=1080:1920,zoompan=z='min(zoom+0.0012,1.25)':d=90:s=1080x1920:fps=30,setsar=1,fade=t=in:st=0:d=0.5[v_cta]")
    concat_chain += "[v_outro][v_cta]"

    total_v_parts = 1 + len(clips) + 2
    filters.append(f"{concat_chain}concat=n={total_v_parts}:v=1:a=0[v_base]")

    sub_target = "[v_base]"
    if wm_idx is not None:
        filters.append(f"[{wm_idx}:v]scale=170:-1,format=rgba,colorchannelmixer=aa=0.55[v_wm]")
        filters.append("[v_base][v_wm]overlay=W-w-36:36[v_wm_done]")
        sub_target = "[v_wm_done]"

    safe_ass = str(ass_file).replace("\\", "/").replace(":", "\\:")
    filters.append(f"{sub_target}subtitles='{safe_ass}':fontsdir=fonts,format=yuv420p[v_final]")

    delay_ms = int(intro_sec * 1000)
    if has_bgm and bgm_idx is not None:
        filters.append(f"[{voice_idx}:a]adelay={delay_ms}|{delay_ms},aresample=44100[a_voice]")
        filters.append(f"[{bgm_idx}:a]volume=0.14,aresample=44100[a_bgm]")
        filters.append("[a_voice][a_bgm]amix=inputs=2:duration=first[a_final]")
    else:
        filters.append(f"[{voice_idx}:a]adelay={delay_ms}|{delay_ms},aresample=44100[a_final]")

    final_out = TEMP_DIR / f"{mode}_final.mp4"
    cmd = [
        "ffmpeg", "-y",
        *inputs,
        "-filter_complex", ";".join(filters),
        "-map", "[v_final]",
        "-map", "[a_final]",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "20",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        str(final_out),
    ]
    subprocess.run(cmd, check=True)
    return str(final_out)
