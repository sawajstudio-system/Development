import os, subprocess, random
from PIL import Image, ImageDraw, ImageFont
from config9.paths3 import TEMP_DIR
def render_video(stock_vids, voice_path, ass_file, audio_dur, mode):
    def make_card(txt):
        img = Image.new("RGB", (1080, 1920), random.choice([(10,10,12), (15,23,42)]))
        d = ImageDraw.Draw(img)
        try: f = ImageFont.truetype(f"fonts/{random.choice(['Oswald-Bold', 'Montserrat-Bold'])}.ttf", 90)
        except: f = ImageFont.load_default()
        d.text((540, 850), txt, font=f, fill=(255, 255, 255), anchor="mm")
        p = TEMP_DIR / f"{txt}.jpg"
        img.save(p)
        return str(p)
    
    intro, outro, cta = make_card("SAWAJ STUDIO"), make_card("JAZAKALLAH KHAIR"), make_card("SUBSCRIBE NOW")
    logo_path = "logo19/logo_transparent.png"
    
    inputs = ["-loop", "1", "-t", "3", "-i", intro]
    for vid in stock_vids: inputs.extend(["-stream_loop", "-1", "-i", vid])
    inputs.extend(["-loop", "1", "-t", "3", "-i", outro, "-loop", "1", "-t", "3", "-i", cta, "-i", voice_path])
    
    num_stocks = len(stock_vids)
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
    
    if os.path.exists(logo_path):
        v_filters.append(f"[{num_stocks+4}:v]scale=200:-1[logo]")
        v_filters.append(f"[v_concat][logo]overlay=W-w-40:40[v_logo]")
        v_filters.append(f"[v_logo]subtitles={ass_file}:fontsdir=fonts[v_final]")
    else:
        v_filters.append(f"[v_concat]subtitles={ass_file}:fontsdir=fonts[v_final]")

    v_filters.append(f"[{num_stocks+3}:a]adelay=3000|3000[aout]")
    
    final_out = TEMP_DIR / f"{mode}_final_output.mp4"
    cmd = ["ffmpeg", "-y"] + inputs + ["-filter_complex", ";".join(v_filters), "-map", "[v_final]", "-map", "[aout]", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-c:a", "aac", "-shortest", str(final_out)]
    subprocess.run(cmd, check=True)
    return str(final_out)
