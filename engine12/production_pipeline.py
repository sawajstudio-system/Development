import os
import subprocess
import requests
import asyncio
import edge_tts
import json
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from config9.paths3 import TEMP_DIR
from islamic_data18.get_hadith_fetching3 import fetch_daily_islamic_content
from ai_text6.base2 import generate_script_bundle
from gdrive_upload15.gdrive_upload_worker5 import upload_to_gdrive
from engine12.ffmpeg_render_worker5 import probe_duration

FONTS = {"hi": ["Mukta"], "ar": ["NotoNaskhArabic", "Cairo"], "en": ["Oswald"]}

def send_telegram_msg(message):
    token = os.getenv("TELEGRAM_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id: return
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    try: requests.post(url, json={"chat_id": chat_id, "text": message, "parse_mode": "HTML"}, timeout=10)
    except Exception: pass

def generate_premium_voice(text):
    out_path = TEMP_DIR / "voiceover.mp3"
    try:
        from gtts import gTTS
        gTTS(text=text, lang='hi', slow=False).save(str(out_path))
        return str(out_path)
    except Exception: pass
    async def _synth():
        communicate = edge_tts.Communicate(text, "hi-IN-MadhurNeural")
        await communicate.save(str(out_path))
    asyncio.run(_synth())
    return str(out_path)

def download_bgm():
    bgm_url = "https://github.com/rafaelreis-hotmart/Audio-Sample-files/raw/master/sample.mp3"
    out_path = TEMP_DIR / "bgm.mp3"
    try:
        r = requests.get(bgm_url, stream=True, timeout=30)
        with open(out_path, 'wb') as f:
            for chunk in r.iter_content(chunk_size=1024*1024): f.write(chunk)
        return str(out_path)
    except Exception:
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", "10", "-q:a", "9", "-acodec", "libmp3lame", str(out_path)], check=True)
        return str(out_path)

def fetch_multiple_stock_videos(mode):
    num_videos = {"story": 2, "short": 3, "long": 4}.get(mode, 2)
    queries = ["mosque cinematic", "islamic calligraphy", "quran on stand", "praying muslim"]
    random.shuffle(queries)
    downloaded = []
    px_key = os.getenv("PEXELS_API_KEY")
    for i in range(num_videos):
        out_path = TEMP_DIR / f"stock_{i}.mp4"
        try:
            headers = {"Authorization": px_key}
            url = f"https://api.pexels.com/videos/search?query={queries[i % len(queries)]}&orientation=portrait&per_page=1"
            resp = requests.get(url, headers=headers, timeout=30)
            if resp.status_code == 200:
                for vid in resp.json().get("videos", []):
                    for vfile in vid.get("video_files", []):
                        if vfile.get("width", 0) >= 1080:
                            v_resp = requests.get(vfile["link"], stream=True)
                            with open(out_path, 'wb') as f:
                                for chunk in v_resp.iter_content(chunk_size=1024*1024): f.write(chunk)
                            downloaded.append(str(out_path))
                            break
        except Exception: pass
    
    if not downloaded: 
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x0f172a:s=1080x1920:r=30:d=10", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(TEMP_DIR / "fallback.mp4")], check=True)
        downloaded.append(str(TEMP_DIR / "fallback.mp4"))
    while len(downloaded) < num_videos: downloaded.append(downloaded[0])
    return downloaded

def create_dynamic_ass(segments, audio_duration):
    ass_path = TEMP_DIR / "dynamic_text.ass"
    # High visibility border and shadow
    header = f"[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Default,Oswald,65,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,4,2,1,80,10,150,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    colors = [("00FF00", "9314FF", "00D7FF"), ("FFFF00", "FF00FF", "00FFFF"), ("FFA500", "00CED1", "FF69B4")]

    with open(ass_path, "w", encoding="utf-8") as f:
        f.write(header)
        time_per_seg = audio_duration / len(segments)
        start_time = 3.0 
        for i, seg in enumerate(segments):
            end_time = start_time + time_per_seg
            s_str = f"0:{int(start_time//60):02d}:{start_time%60:05.2f}"
            e_str = f"0:{int(end_time//60):02d}:{end_time%60:05.2f}"
            ar = " ".join(seg.get("ar", "").split()[:2])
            hi = " ".join(seg.get("hi", "").split()[:2])
            en = " ".join(seg.get("en", "").split()[:2])
            c = colors[i % len(colors)]
            
            line1 = f"{{\\c&H{c[0]}&\\bord4\\shad2}}● {{\\fnNotoNaskhArabic}} {ar}"
            line2 = f"{{\\c&H{c[1]}&\\bord4\\shad2}}● {{\\fnMukta}} {hi}"
            line3 = f"{{\\c&H{c[2]}&\\bord4\\shad2}}● {{\\fnOswald}} {en}"
            f.write(f"Dialogue: 0,{s_str},{e_str},Default,,0,0,0,,{line1}\\N{line2}\\N{line3}\n")
            start_time = end_time
    return str(ass_path)

def run_production(mode="story"):
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    content = fetch_daily_islamic_content(set())
    script = generate_script_bundle(content, mode)
    segs = script.get("segments", [])[:5]
    
    voice_path = generate_premium_voice(script.get("hindi_narration", ""))
    bgm_path = download_bgm()
    audio_dur = probe_duration(voice_path)
    if audio_dur < 5: audio_dur = 15.0
    
    stock_vids = fetch_multiple_stock_videos(mode)
    ass_file = create_dynamic_ass(segs, audio_dur)
    final_out = TEMP_DIR / f"{mode}_final_output.mp4"
    
    # Check for transparent logo
    logo_path = "logo19/logo_transparent.png"
    has_logo = os.path.exists(logo_path)

    inputs = ["-loop", "1", "-t", "3", "-i", "logo19/intro.jpg"] # Just a dummy placeholder if needed, or use generated cards
    # Use dynamic card logic for intro/outro
    from PIL import Image, ImageDraw, ImageFont
    def make_card(txt):
        img = Image.new("RGB", (1080, 1920), (10,10,12))
        d = ImageDraw.Draw(img)
        try: f = ImageFont.truetype("fonts/Oswald-Bold.ttf", 90)
        except: f = ImageFont.load_default()
        d.text((540, 850), txt, font=f, fill=(255, 255, 255), anchor="mm")
        p = TEMP_DIR / f"{txt}.jpg"
        img.save(p)
        return str(p)
    
    intro_img = make_card("SAWAJ STUDIO")
    outro_img = make_card("JAZAKALLAH KHAIR")
    cta_img = make_card("SUBSCRIBE NOW")

    inputs = ["-loop", "1", "-t", "3", "-i", intro_img]
    for vid in stock_vids: inputs.extend(["-stream_loop", "-1", "-i", vid])
    inputs.extend(["-loop", "1", "-t", "3", "-i", outro_img, "-loop", "1", "-t", "3", "-i", cta_img])
    inputs.extend(["-i", voice_path, "-stream_loop", "-1", "-i", bgm_path])
    
    logo_idx = -1
    if has_logo:
        inputs.extend(["-i", logo_path])
        logo_idx = len(inputs) // 2 - 1 # Get index based on inputs array

    v_filters = []
    concat_inputs = ""
    num_stocks = len(stock_vids)
    
    v_filters.append("[0:v]scale=1080:1920,fps=30,setsar=1,fade=t=in:st=0:d=1,fade=t=out:st=2:d=1[intro]")
    concat_inputs += "[intro]"
    for i in range(num_stocks):
        v_filters.append(f"[{i+1}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1,eq=brightness=0.05:contrast=1.1:saturation=1.2,trim=duration={audio_dur/num_stocks}[s{i}]")
        concat_inputs += f"[s{i}]"
    v_filters.append(f"[{num_stocks+1}:v]scale=1080:1920,fps=30,setsar=1,fade=t=in:st=0:d=1,fade=t=out:st=2:d=1[outro]")
    v_filters.append(f"[{num_stocks+2}:v]scale=1080:1920,fps=30,setsar=1,fade=t=in:st=0:d=1,fade=t=out:st=2:d=1[cta]")
    concat_inputs += "[outro][cta]"
    
    v_filters.append(f"{concat_inputs}concat=n={num_stocks+3}:v=1:a=0[v_concat]")
    
    # Apply Logo if exists
    if has_logo:
        v_filters.append(f"[{logo_idx}:v]scale=200:-1[logo]")
        v_filters.append(f"[v_concat][logo]overlay=W-w-40:40[v_logo]")
        v_filters.append(f"[v_logo]subtitles={ass_file}:fontsdir=fonts[v_final]")
    else:
        v_filters.append(f"[v_concat]subtitles={ass_file}:fontsdir=fonts[v_final]")

    v_filters.append(f"[{num_stocks+3}:a]adelay=3000|3000[voice]")
    v_filters.append(f"[{num_stocks+4}:a]volume=0.15[bgm]")
    v_filters.append("[voice][bgm]amix=inputs=2:duration=first[aout]")
    
    cmd = ["ffmpeg", "-y"] + inputs + [
        "-filter_complex", ";".join(v_filters),
        "-map", "[v_final]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-c:a", "aac", "-shortest", str(final_out)
    ]
    subprocess.run(cmd, check=True)
    
    try: 
        drive_id = upload_to_gdrive(str(final_out), mode)
        if drive_id: send_telegram_msg(f"✅ <b>Video Generated!</b>\n\n<b>Mode:</b> {mode}\n<a href='https://drive.google.com/file/d/{drive_id}/view'>Watch Here</a>")
    except Exception: pass
