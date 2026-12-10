import os, subprocess, random, requests
from PIL import Image, ImageDraw, ImageFont
from config9.paths3 import TEMP_DIR
def render_video(stock_vids, voice_path, ass_file, audio_dur, mode):
    # Netflix Style Cinematic Cards
    def make_card(txt, subtitle=""):
        img = Image.new("RGB", (1080, 1920), (8, 12, 20)) # Very Dark Blue/Black
        d = ImageDraw.Draw(img)
        try: 
            f = ImageFont.truetype(f"fonts/{random.choice(['Oswald-Bold', 'Montserrat-Bold'])}.ttf", 100)
            f_sub = ImageFont.truetype(f"fonts/{random.choice(['Oswald-Bold', 'Montserrat-Bold'])}.ttf", 50)
        except: 
            f = f_sub = ImageFont.load_default()
        d.text((540, 850), txt, font=f, fill=(255, 255, 255), anchor="mm")
        if subtitle:
            d.text((540, 980), subtitle, font=f_sub, fill=(150, 150, 150), anchor="mm")
        p = TEMP_DIR / f"{txt}.jpg"
        img.save(p)
        return str(p)
    
    intro = make_card("SAWAJ STUDIO", "A Cinematic Experience")
    outro = make_card("JAZAKALLAH KHAIR", "Share the Khair")
    cta = make_card("SUBSCRIBE NOW", "@SawajStudio")

    # Download BGM
    bgm_path = TEMP_DIR / "bgm.mp3"
    try:
        r = requests.get("https://github.com/rafaelreis-hotmart/Audio-Sample-files/raw/master/sample.mp3", stream=True, timeout=30)
        with open(bgm_path, 'wb') as f:
            for chunk in r.iter_content(chunk_size=1024*1024): f.write(chunk)
    except Exception: bgm_path = None

    logo_path = "logo19/logo_transparent.png"
    inputs = ["-loop", "1", "-t", "3", "-i", intro]
    for vid in stock_vids: inputs.extend(["-stream_loop", "-1", "-i", vid])
    inputs.extend(["-loop", "1", "-t", "3", "-i", outro, "-loop", "1", "-t", "3", "-i", cta, "-i", voice_path])
    
    num_stocks = len(stock_vids)
    if bgm_path: inputs.extend(["-stream_loop", "-1", "-i", str(bgm_path)])
    if os.path.exists(logo_path): inputs.extend(["-i", logo_path])
    
    v_filters = [f"[0:v]scale=1080:1920,fps=30,setsar=1,fade=t=in:st=0:d=1,fade=t=out:st=2:d=1[intro]"]
    concat = "[intro]"
    for i in range(num_stocks):
        v_filters.append(f"[{i+1}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1,eq=brightness=0.1:contrast=1.2:saturation=1.3,trim=duration={audio_dur/num_stocks}[s{i}]")
        concat += f"[s{i}]"
    v_filters.append(f"[{num_stocks+1}:v]scale=1080:1920,fps=30,setsar=1,fade=t=in:st=0:d=1,fade=t=out:st=2:d=1[outro]")
    v_filters.append(f"[{num_stocks+2}:v]scale=1080:1920,fps=30,setsar=1,fade=t=in:st=0:d=1,fade=t=out:st=2:d=1[cta]")
    concat += "[outro][cta]"
    v_filters.append(f"{concat}concat=n={num_stocks+3}:v=1:a=0[v_concat]")
    
    # Add Logo Overlay
    logo_idx = num_stocks + 3 + (1 if bgm_path else 0)
    if os.path.exists(logo_path):
        v_filters.append(f"[{logo_idx}:v]scale=200:-1[logo]")
        v_filters.append(f"[v_concat][logo]overlay=W-w-40:40[v_logo]")
        v_filters.append(f"[v_logo]subtitles={ass_file}:fontsdir=fonts[v_final]")
    else:
        v_filters.append(f"[v_concat]subtitles={ass_file}:fontsdir=fonts[v_final]")

    # Audio Mixing (Voice + BGM)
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
