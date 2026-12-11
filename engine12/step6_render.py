import os
import random
import subprocess
import requests
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from config9.paths3 import TEMP_DIR, track_used

def _build_card(title: str, subtitle: str, kind: str, logo_path: str) -> str:
    bgs = [(9, 14, 28), (22, 12, 34), (7, 25, 22), (26, 14, 16), (12, 16, 24)]
    bg = random.choice(bgs)
    glow = random.choice([(0, 210, 255), (255, 200, 50), (60, 255, 170), (140, 120, 255)])
    fg = random.choice([(255, 255, 255), (255, 223, 100), (190, 245, 255)])
    font_file = random.choice(["fonts/Montserrat-Bold.ttf", "fonts/Oswald-Bold.ttf", "fonts/Cairo-Bold.ttf"])

    img = Image.new("RGBA", (1080, 1920), bg + (255,))
    glow_layer = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow_layer)
    gdraw.ellipse([140, 560, 940, 1360], fill=glow + (55,))
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(120))
    img = Image.alpha_composite(img, glow_layer)

    draw = ImageDraw.Draw(img)
    try:
        f_big = ImageFont.truetype(font_file, 88)
        f_sub = ImageFont.truetype(font_file, 44)
    except Exception:
        f_big = f_sub = ImageFont.load_default()

    if kind == "intro" and logo_path and os.path.exists(logo_path):
        try:
            lg = Image.open(logo_path).convert("RGBA")
            lg.thumbnail((280, 280))
            img.alpha_composite(lg, ((1080 - lg.width) // 2, 540))
        except Exception:
            pass
        draw.text((540, 920), title, font=f_big, fill=fg, anchor="mm")
        draw.text((540, 1040), subtitle, font=f_sub, fill=(210, 220, 235), anchor="mm")
    elif kind == "outro":
        draw.text((540, 900), title, font=f_big, fill=fg, anchor="mm")
        draw.text((540, 1030), subtitle, font=f_sub, fill=(210, 220, 235), anchor="mm")
    else:
        draw.text((540, 900), title, font=f_big, fill=glow, anchor="mm")
        draw.text((540, 1030), subtitle, font=f_sub, fill=fg, anchor="mm")

    out_file = TEMP_DIR / f"{kind}_{random.randint(1000, 9999)}.png"
    img.convert("RGB").save(out_file, quality=95)
    return str(out_file)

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

    intro_img = _build_card("SAWAJ STUDIO", random.choice(["Authentic Wisdom", "Daily Reflection", "Pure Guidance"]), "intro", logo_path)
    outro_img = _build_card("JAZAKALLAH KHAIR", random.choice(["Share the Good", "May Allah Bless You"]), "outro", logo_path)
    cta_img = _build_card("SUBSCRIBE NOW", "@SawajStudio", "cta", logo_path)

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

    inputs = [
        "-loop", "1", "-t", str(intro_sec), "-i", intro_img,
    ]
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
        f"[0:v]scale=1080:1920,zoompan=z='min(zoom+0.0015,1.35)':d=90:s=1080x1920:fps=30,setsar=1,fade=t=in:st=0:d=0.6,fade=t=out:st=2.4:d=0.6[v_intro]"
    ]
    concat_chain = "[v_intro]"
    for i in range(len(clips)):
        filters.append(
            f"[{1 + i}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1,trim=duration={per_clip},setpts=PTS-STARTPTS[v_c{i}]"
        )
        concat_chain += f"[v_c{i}]"

    outro_in = 1 + len(clips)
    cta_in = 2 + len(clips)
    filters.append(f"[{outro_in}:v]scale=1080:1920,fps=30,setsar=1,fade=t=in:st=0:d=0.5[v_outro]")
    filters.append(f"[{cta_in}:v]scale=1080:1920,fps=30,setsar=1,fade=t=in:st=0:d=0.5[v_cta]")
    concat_chain += "[v_outro][v_cta]"

    total_v_parts = 1 + len(clips) + 2
    filters.append(f"{concat_chain}concat=n={total_v_parts}:v=1:a=0[v_base]")

    sub_target = "[v_base]"
    if wm_idx is not None:
        filters.append(f"[{wm_idx}:v]scale=170:-1,format=rgba,colorchannelmixer=aa=0.55[v_wm]")
        filters.append(f"[v_base][v_wm]overlay=W-w-36:36[v_wm_done]")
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
