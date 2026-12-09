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

# 1. BULLETPROOF VOICE (ElevenLabs -> gTTS -> Edge-TTS)
def generate_premium_voice(text):
    out_path = TEMP_DIR / "voiceover.mp3"
    el_key = os.getenv("ELEVENLABS_API_KEY")
    el_voice = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")
    
    # Try 1: ElevenLabs (Best Quality)
    if el_key:
        try:
            url = f"https://api.elevenlabs.io/v1/text-to-speech/{el_voice}"
            headers = {"Accept": "audio/mpeg", "Content-Type": "application/json", "xi-api-key": el_key}
            data = {"text": text, "model_id": "eleven_multilingual_v2"}
            res = requests.post(url, json=data, headers=headers, timeout=60)
            if res.status_code == 200:
                out_path.write_bytes(res.content)
                print("✅ ElevenLabs Voice Generated")
                return str(out_path)
            else:
                print(f"⚠️ ElevenLabs Failed: {res.text}")
        except Exception as e:
            print(f"⚠️ ElevenLabs Error: {e}")

    # Try 2: Google TTS (Highly Reliable)
    try:
        print("Trying Google TTS...")
        from gtts import gTTS
        tts = gTTS(text=text, lang='hi', slow=False)
        tts.save(str(out_path))
        print("✅ Google TTS Voice Generated")
        return str(out_path)
    except Exception as e:
        print(f"⚠️ Google TTS Error: {e}")

    # Try 3: Edge-TTS (Often blocked on GitHub)
    try:
        print("Trying Edge TTS...")
        async def _synth():
            communicate = edge_tts.Communicate(text, "hi-IN-MadhurNeural")
            await communicate.save(str(out_path))
        asyncio.run(_synth())
        print("✅ Edge TTS Voice Generated")
        return str(out_path)
    except Exception as e:
        print(f"⚠️ Edge TTS Error: {e}")
        
    raise RuntimeError("❌ All TTS methods failed. Please check your API Keys.")

def download_bgm():
    bgm_url = "https://cdn.pixabay.com/download/audio/2022/03/15/audio_c8c8a73467.mp3" 
    out_path = TEMP_DIR / "bgm.mp3"
    try:
        r = requests.get(bgm_url, stream=True, timeout=30)
        with open(out_path, 'wb') as f:
            for chunk in r.iter_content(chunk_size=1024*1024):
                f.write(chunk)
        return str(out_path)
    except Exception:
        return None

# 2. BACKGROUND (Cinematic Pexels)
def fetch_premium_stock_video():
    out_path = TEMP_DIR / "stock_video.mp4"
    queries = ["mosque night cinematic", "islamic calligraphy", "quran on stand", "muslim praying", "nature islamic"]
    query = random.choice(queries)
    
    px_key = os.getenv("PEXELS_API_KEY")
    if px_key:
        try:
            headers = {"Authorization": px_key}
            url = f"https://api.pexels.com/videos/search?query={query}&orientation=portrait&per_page=3"
            resp = requests.get(url, headers=headers, timeout=30)
            if resp.status_code == 200:
                for vid in resp.json().get("videos", []):
                    for vfile in vid.get("video_files", []):
                        if vfile.get("width", 0) >= 1080:
                            v_resp = requests.get(vfile["link"], stream=True)
                            with open(out_path, 'wb') as f:
                                for chunk in v_resp.iter_content(chunk_size=1024*1024):
                                    f.write(chunk)
                            return str(out_path)
        except Exception: pass
    raise RuntimeError("Stock video failed.")

# 3. APPLE/NETFLIX STYLE CARDS
def create_dynamic_card(title, subtitle, filename, style_type):
    bg = (10, 10, 12)
    img = Image.new("RGB", (1080, 1920), bg)
    draw = ImageDraw.Draw(img)
    try:
        f_title = ImageFont.truetype("fonts/Montserrat-Bold.ttf", 90)
        f_sub = ImageFont.truetype("fonts/Montserrat-Bold.ttf", 45)
    except:
        f_title = f_sub = ImageFont.load_default()
    
    if style_type == "intro":
        draw.text((540, 850), title, font=f_title, fill=(255, 255, 255), anchor="mm")
        draw.text((540, 960), subtitle, font=f_sub, fill=(150, 150, 150), anchor="mm")
    elif style_type == "outro":
        draw.text((540, 850), title, font=f_title, fill=(255, 215, 0), anchor="mm")
        draw.text((540, 960), subtitle, font=f_sub, fill=(200, 200, 200), anchor="mm")
    else:
        draw.rounded_rectangle([200, 800, 880, 950], radius=20, fill=(255, 255, 255))
        draw.text((540, 875), title, font=f_sub, fill=bg, anchor="mm")
        draw.text((540, 1050), subtitle, font=f_sub, fill=(150, 150, 150), anchor="mm")
    
    path = TEMP_DIR / filename
    img.save(path)
    return str(path)

# 4. DYNAMIC TEXT (Color Change & Fade Effect)
def create_dynamic_ass(segments, audio_duration):
    ass_path = TEMP_DIR / "dynamic_text.ass"
    header = "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Default,Montserrat-Bold,65,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,2,0,5,10,10,10,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    
    colors = [
        ("&H00FF00&", "&H9314FF&", "&H00D7FF&"), 
        ("&HFFFF00&", "&HFF00FF&", "&H00FFFF&"), 
        ("&H00A5FF&", "&HFF7F50&", "&H00FF7F&")  
    ]

    with open(ass_path, "w", encoding="utf-8") as f:
        f.write(header)
        num_segs = len(segments)
        if num_segs == 0: return str(ass_path)
        
        time_per_seg = audio_duration / num_segs
        start_time = 3.0
        
        for i, seg in enumerate(segments):
            end_time = start_time + time_per_seg
            s_str = f"0:{int(start_time//60):02d}:{start_time%60:05.2f}"
            e_str = f"0:{int(end_time//60):02d}:{end_time%60:05.2f}"
            
            ar = " ".join(seg.get("ar", "").split()[:2])
            hi = " ".join(seg.get("hi", "").split()[:2])
            en = " ".join(seg.get("en", "").split()[:2])
            
            c = colors[i % len(colors)]
            text = f"{{\\fad(200,200)\\c{c[0]}}}● {ar}\\N{{\\fad(200,200)\\c{c[1]}}}● {hi}\\N{{\\fad(200,200)\\c{c[2]}}}● {en}"
            
            f.write(f"Dialogue: 0,{s_str},{e_str},Default,,0,0,0,,{text}\n")
            start_time = end_time
    return str(ass_path)

# 5. MAIN PIPELINE
def run_production(mode="story"):
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    
    content = fetch_daily_islamic_content(set())
    script = generate_script_bundle(content, mode)
    segs = script.get("segments", [])[:3]
    
    voice_path = generate_premium_voice(script.get("hindi_narration", ""))
    bgm_path = download_bgm()
    audio_dur = probe_duration(voice_path)
    if audio_dur < 5: audio_dur = 15.0
    
    stock_vid = fetch_premium_stock_video()
    
    intro_img = create_dynamic_card("SAWAJ STUDIO", "A Cinematic Experience", "intro.jpg", "intro")
    outro_img = create_dynamic_card("JAZAKALLAH KHAIR", "Share the Khair", "outro.jpg", "outro")
    cta_img = create_dynamic_card("SUBSCRIBE NOW", "@SawajStudio", "cta.jpg", "cta")
    
    ass_file = create_dynamic_ass(segs, audio_dur)
    final_out = TEMP_DIR / f"{mode}_final_output.mp4"
    
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-t", "3", "-i", intro_img,
        "-stream_loop", "-1", "-i", stock_vid,
        "-loop", "1", "-t", "3", "-i", outro_img,
        "-loop", "1", "-t", "3", "-i", cta_img,
        "-i", voice_path,
        "-stream_loop", "-1", "-i", bgm_path,
        "-filter_complex",
        f"[1:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,eq=contrast=1.1:saturation=1.2,trim=duration={audio_dur},subtitles={ass_file}:fontsdir=fonts[main_text];"
        "[0:v]scale=1080:1920,fade=t=in:st=0:d=1,fade=t=out:st=2:d=1[intro];"
        "[2:v]scale=1080:1920,fade=t=in:st=0:d=1,fade=t=out:st=2:d=1[outro];"
        "[3:v]scale=1080:1920,fade=t=in:st=0:d=1,fade=t=out:st=2:d=1[cta];"
        "[intro][main_text][outro][cta]concat=n=4:v=1:a=0[v];"
        "[5:a]volume=0.15[bgm];"
        "[4:a][bgm]amix=inputs=2:duration=first[aout]",
        "-map", "[v]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-c:a", "aac", "-shortest", str(final_out)
    ]
    subprocess.run(cmd, check=True)
    
    try: upload_to_gdrive(str(final_out), mode)
    except Exception: pass
        
    try:
        history_file = Path("engine12/state12.1/used_history1.json")
        used = []
        if history_file.exists():
            used = json.loads(history_file.read_text()).get("used_ids", [])
        item_id = content.get("id")
        if item_id and item_id not in used:
            used.append(item_id)
            history_file.write_text(json.dumps({"used_ids": used[-1000:]}, indent=2))
    except Exception: pass

    return str(final_out)
