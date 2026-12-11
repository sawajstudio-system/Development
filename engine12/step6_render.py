import os, subprocess, random, requests
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from config9.paths3 import TEMP_DIR
def make_card(title, subtitle, card_type):
    bg = random.choice([(8, 12, 20), (15, 10, 25), (5, 20, 15), (25, 5, 15)])
    img = Image.new("RGB", (1080, 1920), bg)
    d = ImageDraw.Draw(img)
    glow = random.choice([(0, 150, 255), (255, 215, 0), (0, 255, 127), (255, 20, 147), (150, 0, 255)])
    d.ellipse([-400, -400, 600, 600], fill=glow + (10,))
    img = img.filter(ImageFilter.GaussianBlur(100))
    d = ImageDraw.Draw(img)
    try: f1, f2 = ImageFont.truetype(f"fonts/{random.choice(['Oswald-Bold', 'Montserrat-Bold'])}.ttf", 100), ImageFont.truetype("fonts/Oswald-Bold.ttf", 50)
    except: f1 = f2 = ImageFont.load_default()
    color = random.choice([(255, 255, 255), (255, 215, 0), (200, 220, 255), (0, 255, 127)])
    if card_type == "intro":
        d.text((540, 800), title, font=f1, fill=color, anchor="mm"); d.text((540, 950), subtitle, font=f2, fill=(150, 150, 150), anchor="mm")
    elif card_type == "outro":
        d.text((540, 850), title, font=f1, fill=color, anchor="mm"); d.text((540, 1000), subtitle, font=f2, fill=(150, 150, 150), anchor="mm")
    else:
        d.rounded_rectangle([200, 800, 880, 1000], radius=30, outline=glow, width=5); d.text((540, 850), title, font=f1, fill=color, anchor="mm"); d.text((540, 1050), subtitle, font=f2, fill=(200, 200, 200), anchor="mm")
    p = TEMP_DIR / f"{card_type}_{random.randint(1,100)}.jpg"; img.save(p); return str(p)
def render_video(stock_vids, voice_path, ass_file, audio_dur, mode):
    intro, outro, cta = make_card("SAWAJ STUDIO", "A Cinematic Experience", "intro"), make_card("JAZAKALLAH KHAIR", "Share the Khair", "outro"), make_card("SUBSCRIBE NOW", "@SawajStudio", "cta")
    bgm_path = TEMP_DIR / "bgm.mp3"
    try:
        r = requests.get("https://github.com/rafaelreis-hotmart/Audio-Sample-files/raw/master/sample.mp3", stream=True, timeout=30)
        with open(bgm_path, 'wb') as f:
            for chunk in r.iter_content(chunk_size=1024*1024): f.write(chunk)
    except: bgm_path = None
    logo_path = "logo19/logo_transparent.png"
    inputs = ["-loop", "1", "-t", "3", "-i", intro]
    for vid in stock_vids: inputs.extend(["-stream_loop", "-1", "-i", vid])
    inputs.extend(["-loop", "1", "-t", "3", "-i", outro, "-loop", "1", "-t", "3", "-i", cta, "-i", voice_path])
    num_stocks = len(stock_vids)
    if bgm_path: inputs.extend(["-stream_loop", "-1", "-i", str(bgm_path)])
    if os.path.exists(logo_path): inputs.extend(["-i", logo_path])
    v_filters = ["[0:v]scale=1080:1920,zoompan=z='min(zoom+0.0015,1.5)':d=90:s=1080x1920:fps=30,fade=t=in:st=0:d=1,fade=t=out:st=2:d=1[intro]"]
    concat = "[intro]"
    main_dur = audio_dur - 9.0
    per_stock = max(1.0, main_dur / num_stocks)
    for i in range(num_stocks):
        v_filters.append(f"[{i+1}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1,trim=duration={per_stock}[s{i}]")
        concat += f"[s{i}]"
    v_filters.append(f"[{num_stocks+1}:v]scale=1080:1920,fps=30,setsar=1,fade=t=in:st=0:d=1,fade=t=out:st=2:d=1[outro]")
    v_filters.append(f"[{num_stocks+2}:v]scale=1080:1920,fps=30,setsar=1,fade=t=in:st=0:d=1,fade=t=out:st=2:d=1[cta]")
    concat += "[outro][cta]"
    v_filters.append(f"{concat}concat=n={num_stocks+3}:v=1:a=0[v_concat]")
    logo_idx = num_stocks + 3 + (1 if bgm_path else 0)
    if os.path.exists(logo_path):
        v_filters.append(f"[{logo_idx}:v]scale=200:-1[logo]")
        v_filters.append(f"[v_concat][logo]overlay=W-w-40:40[v_logo]")
        v_filters.append(f"[v_logo]subtitles={ass_file}:fontsdir=fonts[v_final]")
    else: v_filters.append(f"[v_concat]subtitles={ass_file}:fontsdir=fonts[v_final]")
    voice_idx, bgm_idx = num_stocks + 3, num_stocks + 4
    if bgm_path:
        v_filters.append(f"[{voice_idx}:a]adelay=3000|3000[voice]"); v_filters.append(f"[{bgm_idx}:a]volume=0.15[bgm]"); v_filters.append("[voice][bgm]amix=inputs=2:duration=first[aout]")
    else: v_filters.append(f"[{voice_idx}:a]adelay=3000|3000[aout]")
    final_out = TEMP_DIR / f"{mode}_final_output.mp4"
    cmd = ["ffmpeg", "-y"] + inputs + ["-filter_complex", ";".join(v_filters), "-map", "[v_final]", "-map", "[aout]", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-c:a", "aac", "-shortest", str(final_out)]
    subprocess.run(cmd, check=True); return str(final_out)
