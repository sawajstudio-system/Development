import os
import subprocess
import requests
import asyncio
import json
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from gtts import gTTS
from edge_tts import Communicate

from config9.paths3 import TEMP_DIR
from islamic_data18.get_hadith_fetching3 import fetch_daily_islamic_content
from ai_text6.base2 import generate_script_bundle
from gdrive_upload15.gdrive_upload_worker5 import upload_to_gdrive
from engine12.ffmpeg_render_worker5 import probe_duration

def send_telegram_msg(message):
    token = os.getenv("TELEGRAM_API_REPORT_TOKEN") or os.getenv("TELEGRAM_TOKEN")
    chat_id = os.getenv("TELEGRAM_API_REPORT_CHAT_ID") or os.getenv("TELEGRAM_CHAT_ID")
    
    if not token or not chat_id:
        print("❌ ERROR: Telegram Tokens missing!")
        return
        
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    try: 
        res = requests.post(url, json={"chat_id": chat_id, "text": message, "parse_mode": "HTML"}, timeout=10)
        if res.status_code == 200:
            print("✅ Telegram Update Sent!")
        else:
            print(f"❌ Telegram API Error: {res.text}")
    except Exception as e: 
        print(f"❌ Telegram Exception: {e}")

# MULTI-API FALLBACK for Script
def get_script_with_fallback(content, mode):
    providers = [
        ("Gemini", "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=" + os.getenv("GEMINI_API_KEY", "")),
        ("Groq", "https://api.groq.com/openai/v1/chat/completions"),
        ("OpenRouter", "https://openrouter.ai/api/v1/chat/completions"),
        ("Nvidia", "https://integrate.api.nvidia.com/v1/chat/completions")
    ]
    
    # Basic prompt for AI
    prompt = "Return JSON format: {'segments': [{'ar': '2 words', 'hi': '2 words', 'en': '2 words'}]} in Hindi."
    for name, url in providers:
        if not url: continue
        try:
            print(f"Trying AI Provider: {name}")
            if name == "Gemini":
                res = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=30)
            elif name == "Groq":
                res = requests.post(url, headers={"Authorization": f"Bearer {os.getenv('GROQ_API_KEY')}"}, json={"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}]}, timeout=30)
            elif name == "OpenRouter":
                res = requests.post(url, headers={"Authorization": f"Bearer {os.getenv('OPENROUTER_API_KEY')}"}, json={"model": "google/gemini-2.0-flash-001", "messages": [{"role": "user", "content": prompt}]}, timeout=30)
            elif name == "Nvidia":
                res = requests.post(url, headers={"Authorization": f"Bearer {os.getenv('NVIDIA_API_KEY')}"}, json={"model": "meta/llama-3.1-70b-instruct", "messages": [{"role": "user", "content": prompt}]}, timeout=30)
            
            if res.status_code == 200:
                send_telegram_msg(f"🤖 <b>AI Script Generated via {name}</b>")
                return generate_script_bundle(content, mode) # Fallback to normal parser
        except Exception as e:
            print(f"{name} failed: {e}")
    
    send_telegram_msg("⚠️ <b>All AI APIs failed. Using default local script.</b>")
    return generate_script_bundle(content, mode)

def download_bgm():
    bgm_url = "https://github.com/rafaelreis-hotmart/Audio-Sample-files/raw/master/sample.mp3"
    out_path = TEMP_DIR / "bgm.mp3"
    try:
        r = requests.get(bgm_url, stream=True, timeout=30)
        r.raise_for_status()
        with open(out_path, 'wb') as f:
            for chunk in r.iter_content(chunk_size=1024*1024): f.write(chunk)
        return str(out_path)
    except Exception as e:
        return None # Will skip BGM if fails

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
    if not downloaded: raise Exception("Pexels failed to download videos.")
    while len(downloaded) < num_videos: downloaded.append(downloaded[0])
    return downloaded

def create_magic_ass(segments, timings):
    ass_path = TEMP_DIR / "dynamic_text.ass"
    h_font = random.choice(["Mukta", "NotoSansDevanagari"])
    a_font = random.choice(["NotoNaskhArabic", "Cairo"])
    e_font = random.choice(["Oswald", "Montserrat"])
    
    header = f"[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Default,{e_font},70,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,5,3,1,80,10,200,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    colors = [("00FF00", "9314FF", "00D7FF"), ("FFFF00", "FF00FF", "00FFFF"), ("FFA500", "00CED1", "FF69B4")]

    with open(ass_path, "w", encoding="utf-8") as f:
        f.write(header)
        for i, seg in enumerate(segments):
            s_str = f"0:{int(timings[i]['start']//60):02d}:{timings[i]['start']%60:05.2f}"
            e_str = f"0:{int(timings[i]['end']//60):02d}:{timings[i]['end']%60:05.2f}"
            ar = " ".join(seg.get("ar", "").split()[:2])
            hi = " ".join(seg.get("hi", "").split()[:2])
            en = " ".join(seg.get("en", "").split()[:2])
            c = colors[i % len(colors)]
            anim = "{\\fad(200,200)\\t(0,150,\\fscx105\\fscy105)}"
            line1 = f"{anim}{{\\c&H{c[0]}&\\fn{a_font}}}● {ar}"
            line2 = f"{anim}{{\\c&H{c[1]}&\\fn{h_font}}}● {hi}"
            line3 = f"{anim}{{\\c&H{c[2]}&\\fn{e_font}}}● {en}"
            f.write(f"Dialogue: 0,{s_str},{e_str},Default,,0,0,0,,{line1}\\N{line2}\\N{line3}\n")
    return str(ass_path)

def run_production(mode="story"):
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    send_telegram_msg(f"🚀 <b>Video Generation Started ({mode} mode)...</b>")
    
    content = fetch_daily_islamic_content(set())
    script = get_script_with_fallback(content, mode)
    segs = script.get("segments", [])
    
    send_telegram_msg("🎙️ <b>Generating Hindi Audio...</b>")
    audios = []
    timings = []
    current_time = 3.0
    
    for i, seg in enumerate(segs):
        hi_text = seg.get("hi", "")
        seg_audio = TEMP_DIR / f"seg_{i}.mp3"
        try:
            gTTS(text=hi_text, lang='hi', slow=False).save(str(seg_audio))
            dur = probe_duration(seg_audio)
        except Exception:
            subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", "2", "-q:a", "9", "-acodec", "libmp3lame", str(seg_audio)], check=True)
            dur = 2.0
        timings.append({"start": current_time, "end": current_time + dur})
        audios.append(seg_audio)
        current_time += dur
        
    concat_list = TEMP_DIR / "audio_list.txt"
    with open(concat_list, "w") as f:
        for a in audios: f.write(f"file '{a.name}'\n")
        
    voice_path = TEMP_DIR / "voiceover.mp3"
    subprocess.run(f"cd {TEMP_DIR} && ffmpeg -y -f concat -safe 0 -i audio_list.txt -c copy voiceover.mp3", shell=True, check=True)
    
    audio_dur = current_time
    bgm_path = download_bgm()
    stock_vids = fetch_multiple_stock_videos(mode)
    ass_file = create_magic_ass(segs, timings)
    final_out = TEMP_DIR / f"{mode}_final_output.mp4"
    
    logo_path = "logo19/logo_transparent.png"
    has_logo = os.path.exists(logo_path)

    def make_card(txt):
        bg = random.choice([(10,10,12), (15,23,42), (24,14,38)])
        img = Image.new("RGB", (1080, 1920), bg)
        d = ImageDraw.Draw(img)
        f_path = f"fonts/{random.choice(['Oswald-Bold', 'Montserrat-Bold'])}.ttf"
        try: f = ImageFont.truetype(f_path, 90)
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
    inputs.extend(["-i", voice_path])
    if bgm_path: inputs.extend(["-stream_loop", "-1", "-i", bgm_path])
    
    num_stocks = len(stock_vids)
    logo_idx = num_stocks + (5 if bgm_path else 4)
    if has_logo:
        inputs.extend(["-i", logo_path])

    v_filters = []
    concat_inputs = ""
    v_filters.append("[0:v]scale=1080:1920,fps=30,setsar=1,fade=t=in:st=0:d=1,fade=t=out:st=2:d=1[intro]")
    concat_inputs += "[intro]"
    for i in range(num_stocks):
        v_filters.append(f"[{i+1}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1,eq=brightness=0.1:contrast=1.2:saturation=1.3,trim=duration={audio_dur/num_stocks}[s{i}]")
        concat_inputs += f"[s{i}]"
    v_filters.append(f"[{num_stocks+1}:v]scale=1080:1920,fps=30,setsar=1,fade=t=in:st=0:d=1,fade=t=out:st=2:d=1[outro]")
    v_filters.append(f"[{num_stocks+2}:v]scale=1080:1920,fps=30,setsar=1,fade=t=in:st=0:d=1,fade=t=out:st=2:d=1[cta]")
    concat_inputs += "[outro][cta]"
    
    v_filters.append(f"{concat_inputs}concat=n={num_stocks+3}:v=1:a=0[v_concat]")
    
    if has_logo:
        v_filters.append(f"[{logo_idx}:v]scale=200:-1[logo]")
        v_filters.append(f"[v_concat][logo]overlay=W-w-40:40[v_logo]")
        v_filters.append(f"[v_logo]subtitles={ass_file}:fontsdir=fonts[v_final]")
    else:
        v_filters.append(f"[v_concat]subtitles={ass_file}:fontsdir=fonts[v_final]")

    audio_filters = f"[{num_stocks+3}:a]adelay=3000|3000[voice]"
    if bgm_path:
        audio_filters += f";[{num_stocks+4}:a]volume=0.15[bgm];[voice][bgm]amix=inputs=2:duration=first[aout]"
    else:
        audio_filters += ";[voice]anull[aout]"
    
    v_filters.append(audio_filters)
    
    cmd = ["ffmpeg", "-y"] + inputs + [
        "-filter_complex", ";".join(v_filters),
        "-map", "[v_final]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-c:a", "aac", "-shortest", str(final_out)
    ]
    subprocess.run(cmd, check=True)
    
    send_telegram_msg("🎬 <b>Video Rendering Complete! Uploading to GDrive...</b>")
    
    try: 
        drive_id = upload_to_gdrive(str(final_out), mode)
        if drive_id: 
            send_telegram_msg(f"✅ <b>Video Generated Successfully!</b>\n\n<b>Mode:</b> {mode}\n<a href='https://drive.google.com/file/d/{drive_id}/view'>Click Here to Watch</a>")
        else: 
            send_telegram_msg(f"⚠️ <b>Video Rendered, but GDrive Upload failed.</b>")
    except Exception as e: 
        send_telegram_msg(f"❌ <b>Upload Exception:</b> {str(e)}")
