import os, subprocess, random, requests, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from config9.paths3 import TEMP_DIR

def create_cinematic_card(title, subtitle, card_type):
    # Random Dark Backgrounds (Netflix Style)
    bg_colors = [(8, 12, 20), (15, 10, 25), (5, 20, 15), (25, 5, 15)]
    bg = random.choice(bg_colors)
    img = Image.new("RGB", (1080, 1920), bg)
    d = ImageDraw.Draw(img)

    # Add Random Glowing Accent (Cinematic Vibe)
    glow_color = random.choice([(0, 150, 255), (255, 215, 0), (0, 255, 127), (255, 20, 147)])
    d.ellipse([-400, -400, 600, 600], fill=glow_color + (10,))
    img = img.filter(ImageFilter.GaussianBlur(100))

    # Re-draw after blur
    d = ImageDraw.Draw(img)
    
    # Pick Random Premium Fonts
    font_choice = random.choice(["Oswald-Bold", "Montserrat-Bold", "Cairo-Bold"])
    try: 
        f_title = ImageFont.truetype(f"fonts/{font_choice}.ttf", random.choice([90, 100, 110]))
        f_sub = ImageFont.truetype(f"fonts/{font_choice}.ttf", 50)
    except: 
        f_title = f_sub = ImageFont.load_default()

    # Random Text Colors
    text_color = random.choice([(255, 255, 255), (255, 215, 0), (200, 220, 255)])

    if card_type == "intro":
        d.text((540, 800), title, font=f_title, fill=text_color, anchor="mm")
        if subtitle: d.text((540, 950), subtitle, font=f_sub, fill=(150, 150, 150), anchor="mm")
    elif card_type == "outro":
        d.text((540, 850), title, font=f_title, fill=text_color, anchor="mm")
        if subtitle: d.text((540, 1000), subtitle, font=f_sub, fill=(150, 150, 150), anchor="mm")
    else:
        # CTA Box Style
        d.rounded_rectangle([200, 800, 880, 1000], radius=30, outline=glow_color, width=5)
        d.text((540, 850), title, font=f_title, fill=text_color, anchor="mm")
        if subtitle: d.text((540, 1050), subtitle, font=f_sub, fill=(200, 200, 200), anchor="mm")

    p = TEMP_DIR / f"{card_type}_{random.randint(1,100)}.jpg"
    img.save(p)
    return str(p)

def render_video(stock_vids, voice_path, ass_file, audio_dur, mode):
    # Create 3 totally random cinematic cards
    intro = create_cinematic_card("SAWAJ STUDIO", random.choice(["A Cinematic Experience", "Daily Wisdom", "Islamic Reflections"]), "intro")
    outro = create_cinematic_card("JAZAKALLAH KHAIR", random.choice(["Share the Khair", "Keep Learning", "Allah Hafiz"]), "outro")
    cta = create_cinematic_card("SUBSCRIBE NOW", "@SawajStudio", "cta")

    # Download BGM
    bgm_path = TEMP_DIR / "bgm.mp3"
    try:
        r = requests.get("https://github.com/rafaelreis-hotmart/Audio-Sample-files/raw/master/sample.mp3", stream=True, timeout=30)
        with open(bgm_path, 'wb') as f:
            for chunk in r.iter_content(chunk_size=1024*1024): f.write(chunk)
    except Exception: bgm_path = None

    logo_path = "logo19/logo_transparent.png"
    
    # Build Inputs
    inputs = ["-loop", "1", "-t", "3", "-i", intro]
    for vid in stock_vids: inputs.extend(["-stream_loop", "-1", "-i", vid])
    inputs.extend(["-loop", "1", "-t", "3", "-i", outro, "-loop", "1", "-t", "3", "-i", cta, "-i", voice_path])
    
    num_stocks = len(stock_vids)
    if bgm_path: inputs.extend(["-stream_loop", "-1", "-i", str(bgm_path)])
    if os.path.exists(logo_path): inputs.extend(["-i", logo_path])
    
    # FFmpeg Filters
    v_filters = []
    
    # 🔥 MAGIC INTRO ANIMATION (Slow Zoom-in & Fade)
    v_filters.append("[0:v]scale=1080:1920,zoompan=z='min(zoom+0.0015,1.5)':d=90:s=1080x1920:fps=30,fade=t=in:st=0:d=1,fade=t=out:st=2:d=1[intro]")
    concat = "[intro]"
    
    # Main Videos (with smooth zoom/scale)
    for i in range(num_stocks):
        v_filters.append(f"[{i+1}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1,eq=brightness=0.1:contrast=1.2:saturation=1.3,trim=duration={audio_dur/num_stocks}[s{i}]")
        concat += f"[s{i}]"
        
    # Outro & CTA (Fade in/out)
    v_filters.append(f"[{num_stocks+1}:v]scale=1080:1920,fps=30,setsar=1,fade=t=in:st=0:d=1,fade=t=out:st=2:d=1[outro]")
    v_filters.append(f"[{num_stocks+2}:v]scale=1080:1920,fps=30,setsar=1,fade=t=in:st=0:d=1,fade=t=out:st=2:d=1[cta]")
    concat += "[outro][cta]"
    
    v_filters.append(f"{concat}concat=n={num_stocks+3}:v=1:a=0[v_concat]")
    
    # Logo Overlay
    logo_idx = num_stocks + 3 + (1 if bgm_path else 0)
    if os.path.exists(logo_path):
        v_filters.append(f"[{logo_idx}:v]scale=200:-1[logo]")
        v_filters.append(f"[v_concat][logo]overlay=W-w-40:40[v_logo]")
        v_filters.append(f"[v_logo]subtitles={ass_file}:fontsdir=fonts[v_final]")
    else:
        v_filters.append(f"[v_concat]subtitles={ass_file}:fontsdir=fonts[v_final]")

    # Audio Mixing
    voice_idx = num_stocks + 3
    bgm_idx = num_stocks + 4
    if bgm_path:
        v_filters.append(f"[{voice_idx}:a]adelay=3000|3000[voice]")
        v_filters.append(f"[{bgm_idx}:a]volume=0.15[bgm]")
        v_filters.append("[voice][bgm]amix=inputs=2:duration=first[aout]")
    else:
        v_filters.append(f"[{voice_idx}:a]adelay=3000|3000[aout]")

    final_out = TEMP_DIR / f"{mode}_final_output.mp4"
    cmd = ["ffmpeg", "-y"] + inputs + ["-filter_complex", ";".join(v_filters), "-map", "[v_final]", "-map", "[aout]", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-c:a", "aac", "-shortest", str(final_out)]
    subprocess.run(cmd, check=True)
    return str(final_out)
