import os
import random
import subprocess
import requests
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from config9.paths3 import TEMP_DIR, track_used

def _build_cinematic_card(kind: str, logo_path: str) -> str:
    themes = [
        {"bg": (8, 13, 26), "glow": (0, 215, 255), "accent": (255, 215, 70), "text": (255, 255, 255)},
        {"bg": (20, 10, 32), "glow": (255, 75, 155), "accent": (90, 240, 220), "text": (255, 248, 252)},
        {"bg": (7, 24, 20), "glow": (50, 255, 165), "accent": (255, 220, 90), "text": (245, 255, 250)},
        {"bg": (24, 14, 16), "glow": (255, 175, 50), "accent": (110, 225, 255), "text": (255, 255, 255)},
        {"bg": (11, 15, 24), "glow": (130, 110, 255), "accent": (0, 245, 212), "text": (255, 255, 255)},
    ]
    th = random.choice(themes)
    font_en = random.choice(["fonts/Montserrat-Bold.ttf", "fonts/Oswald-Bold.ttf", "fonts/Cairo-Bold.ttf"])
    font_hi = random.choice(["fonts/NotoSansDevanagari-Bold.ttf", "fonts/Mukta-Bold.ttf"])

    img = Image.new("RGBA", (1080, 1920), th["bg"] + (255,))
    glow = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([120, 520, 960, 1360], fill=th["glow"] + (65,))
    gd.ellipse([260, 720, 820, 1280], fill=th["accent"] + (35,))
    glow = glow.filter(ImageFilter.GaussianBlur(130))
    img = Image.alpha_composite(img, glow)

    draw = ImageDraw.Draw(img)
    try:
        f_title = ImageFont.truetype(font_en, 84)
        f_sub_hi = ImageFont.truetype(font_hi, 52)
        f_sub_en = ImageFont.truetype(font_en, 40)
    except Exception:
        f_title = f_sub_hi = f_sub_en = ImageFont.load_default()

    if kind == "intro":
        if logo_path and os.path.exists(logo_path):
            try:
                lg = Image.open(logo_path).convert("RGBA")
                lg.thumbnail((270, 270))
                img.alpha_composite(lg, ((1080 - lg.width) // 2, 520))
            except Exception:
                pass
        draw.text((540, 890), "SAWAJ STUDIO", font=f_title, fill=th["text"], anchor="mm")
        draw.text((540, 1005), random.choice(["सही हदीस और क़ुरआन", "Daily Islamic Wisdom"]), font=f_sub_hi, fill=th["accent"], anchor="mm")

    elif kind == "outro":
        ring_r = random.choice([340, 380, 410])
        draw.ellipse([540 - ring_r, 960 - ring_r, 540 + ring_r, 960 + ring_r], outline=th["accent"] + (140,), width=5)
        draw.ellipse([540 - ring_r + 22, 960 - ring_r + 22, 540 + ring_r - 22, 960 + ring_r - 22], outline=th["glow"] + (90,), width=2)
        if logo_path and os.path.exists(logo_path):
            try:
                lg = Image.open(logo_path).convert("RGBA")
                lg.thumbnail((170, 170))
                img.alpha_composite(lg, ((1080 - lg.width) // 2, 650))
            except Exception:
                pass
        outro_hi = random.choice(["जज़ाकल्लाह ख़ैर", "अल्लाह हमें अमल की तौफ़ीक़ दे", "दुआओं में याद रखें"])
        outro_en = random.choice(["JazakAllah Khair", "May Allah Bless You", "Peace & Guidance"])
        draw.text((540, 910), outro_hi, font=f_sub_hi, fill=th["accent"], anchor="mm")
        draw.text((540, 1020), outro_en, font=f_title, fill=th["text"], anchor="mm")
        draw.text((540, 1130), "SAWAJ STUDIO", font=f_sub_en, fill=(210, 220, 235), anchor="mm")

    else:
        # Rich CTA Card
        draw.rounded_rectangle([130, 740, 950, 1180], radius=42, fill=(15, 20, 35, 210), outline=th["accent"] + (220,), width=5)
        cta_top = random.choice(["सवाब की नीयत से शेयर करें", "रोज़ाना सही हदीस सुनें", "इस पैग़ाम को आगे पहुँचाएँ"])
        cta_btn = random.choice(["SUBSCRIBE & SHARE", "FOLLOW @SAWAJSTUDIO", "LIKE • SHARE • SUBSCRIBE"])
        draw.text((540, 845), cta_top, font=f_sub_hi, fill=th["text"], anchor="mm")
        draw.rounded_rectangle([200, 930, 880, 1045], radius=28, fill=th["accent"] + (255,))
        draw.text((540, 987), cta_btn, font=f_sub_en, fill=(12, 16, 28), anchor="mm")
        draw.text((540, 1115), "@SawajStudio", font=f_sub_en, fill=th["glow"], anchor="mm")

    out_p = TEMP_DIR / f"{kind}_{random.randint(1000, 9999)}.png"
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

    intro_img = _build_cinematic_card("intro", logo_path)
    outro_img = _build_cinematic_card("outro", logo_path)
    cta_img = _build_cinematic_card("cta", logo_path)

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
    filters.append(f"[{outro_in}:v]scale=1080:1920,zoompan=z='min(zoom+0.001,1.2)':d=90:s=1080x1920:fps=30,setsar=1,fade=t=in:st=0:d=0.5,fade=t=out:st=2.5:d=0.5[v_outro]")
    filters.append(f"[{cta_in}:v]scale=1080:1920,zoompan=z='min(zoom+0.001,1.2)':d=90:s=1080x1920:fps=30,setsar=1,fade=t=in:st=0:d=0.5[v_cta]")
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
