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

# ---------------------------------------------------------
# 1. DYNAMIC TTS (ElevenLabs -> Edge-TTS)
# ---------------------------------------------------------
def generate_premium_voice(text):
    out_path = TEMP_DIR / "voiceover.mp3"
    el_key = os.getenv("ELEVENLABS_API_KEY")
    el_voice = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")
    
    if el_key:
        try:
            print("Trying ElevenLabs...")
            url = f"https://api.elevenlabs.io/v1/text-to-speech/{el_voice}"
            headers = {"Accept": "audio/mpeg", "Content-Type": "application/json", "xi-api-key": el_key}
            data = {"text": text, "model_id": "eleven_multilingual_v2"}
            res = requests.post(url, json=data, headers=headers, timeout=60)
            if res.status_code == 200:
                out_path.write_bytes(res.content)
                return str(out_path)
        except Exception as e:
            print("ElevenLabs Error:", e)

    print("Falling back to Edge-TTS...")
    async def _synth():
        communicate = edge_tts.Communicate(text, "hi-IN-MadhurNeural")
        await communicate.save(str(out_path))
    asyncio.run(_synth())
    return str(out_path)

# ---------------------------------------------------------
# 2. DYNAMIC STOCK MEDIA (Pexels -> Pixabay)
# ---------------------------------------------------------
def fetch_premium_stock_video():
    out_path = TEMP_DIR / "stock_video.mp4"
    queries = ["mosque night", "islamic calligraphy", "quran on stand", "muslim praying", "nature islamic"]
    query = random.choice(queries)
    
    # Try Pexels
    px_key = os.getenv("PEXELS_API_KEY")
    if px_key:
        try:
            print(f"Trying Pexels for '{query}'...")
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
        except Exception as e:
            print("Pexels Error:", e)

    # Fallback to Pixabay
    pb_key = os.getenv("PIXABAY_API_KEY")
    if pb_key:
        try:
            print(f"Falling back to Pixabay for '{query}'...")
            url = f"https://pixabay.com/api/videos/?key={pb_key}&q={query}&video_type=film&per_page=3"
            resp = requests.get(url, timeout=30)
            if resp.status_code == 200:
                for hit in resp.json().get("hits", []):
                    vfile = hit.get("videos", {}).get("large")
                    if vfile and vfile.get("url"):
                        v_resp = requests.get(vfile["url"], stream=True)
                        with open(out_path, 'wb') as f:
                            for chunk in v_resp.iter_content(chunk_size=1024*1024):
                                f.write(chunk)
                        return str(out_path)
        except Exception as e:
            print("Pixabay Error:", e)

    raise RuntimeError("All stock video sources failed.")

# ---------------------------------------------------------
# 3. DYNAMIC CARDS (Intro, Outro, CTA)
# ---------------------------------------------------------
def create_dynamic_card(title, subtitle, filename, style_type):
    # Different backgrounds for Intro, Outro, CTA
    backgrounds = [(15, 23, 42), (24, 14, 38), (10, 28, 24), (30, 16, 16)]
    bg = random.choice(backgrounds)
    accent = random.choice([(255, 215, 0), (0, 255, 127), (255, 20, 147), (92, 225, 230)])
    
    img = Image.new("RGB", (1080, 1920), bg)
    draw = ImageDraw.Draw(img)
    try:
        f_title = ImageFont.truetype("fonts/NotoSansDevanagari-Bold.ttf", 80)
        f_sub = ImageFont.truetype("fonts/Montserrat-Bold.ttf", 50)
    except:
        f_title = f_sub = ImageFont.load_default()
    
    # Different designs based on type
    if style_type == "intro":
        draw.rectangle([50, 50, 1030, 1870], outline=accent, width=8)
        draw.text((540, 800), title, font=f_title, fill=(255, 255, 255), anchor="mm")
        draw.text((540, 950), subtitle, font=f_sub, fill=accent, anchor="mm")
    elif style_type == "outro":
        draw.ellipse([100, 600, 980, 1300], outline=accent, width=8)
        draw.text((540, 900), title, font=f_title, fill=(255, 255, 255), anchor="mm")
        draw.text((540, 1050), subtitle, font=f_sub, fill=accent, anchor="mm")
    else: # CTA
        draw.rounded_rectangle([150, 700, 930, 1100], radius=40, fill=accent)
        draw.text((540, 800), title, font=f_title, fill=bg, anchor="mm")
        draw.text((540, 1000), subtitle, font=f_sub, fill=bg, anchor="mm")
    
    path = TEMP_DIR / filename
    img.save(path)
    return str(path)

# ---------------------------------------------------------
# 4. DYNAMIC TEXT SUBTITLES (3 languages, 2 words)
# ---------------------------------------------------------
def create_dynamic_ass(segments, audio_duration):
    ass_path = TEMP_DIR / "dynamic_text.ass"
    header = "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Default,Montserrat-Bold,55,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,3,0,5,10,10,10,1\nStyle: Arabic,NotoNaskhArabic-Bold,65,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,3,0,5,10,10,10,1\nStyle: Hindi,NotoSansDevanagari-Bold,60,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,3,0,5,10,10,10,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    
    with open(ass_path, "w", encoding="utf-8") as f:
        f.write(header)
        num_segs = len(segments)
        if num_segs == 0: return str(ass_path)
        
        time_per_seg = audio_duration / num_segs
        start_time = 3.0 # Intro is 3 seconds
        
        for seg in segments:
            end_time = start_time + time_per_seg
            s_str = f"0:{int(start_time//60):02d}:{start_time%60:05.2f}"
            e_str = f"0:{int(end_time//60):02d}:{end_time%60:05.2f}"
            
            ar = " ".join(seg.get("ar", "").split()[:2])
            hi = " ".join(seg.get("hi", "").split()[:2])
            en = " ".join(seg.get("en", "").split()[:2])
            
            text = f"{{\\c&H00FF00&}}● {ar}\\N{{\\c&H9314FF&}}● {hi}\\N{{\\c&H00D7FF&}}● {en}"
            
            f.write(f"Dialogue: 0,{s_str},{e_str},Default,,0,0,0,,{text}\n")
            start_time = end_time
    return str(ass_path)

# ---------------------------------------------------------
# 5. MAIN PIPELINE
# ---------------------------------------------------------
def run_production(mode="story"):
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    
    print("--- 1. Fetching UNIQUE Islamic Content ---")
    # Fetching content with anti-duplicate mechanism inside get_hadith
    content = fetch_daily_islamic_content(set())
    
    print("--- 2. AI Script Generation ---")
    script = generate_script_bundle(content, mode)
    segs = script.get("segments", [])[:3]
    
    print("--- 3. Premium Voice ---")
    voice_path = generate_premium_voice(script.get("hindi_narration", ""))
    audio_dur = probe_duration(voice_path)
    if audio_dur < 5: audio_dur = 15.0
    
    print("--- 4. Random Stock Video ---")
    stock_vid = fetch_premium_stock_video()
    
    print("--- 5. Generating Dynamic Cards ---")
    # Random titles for dynamic feel
    intro_titles = ["Sawaj Studio", "Daily Wisdom", "Quran & Sunnah", "Islamic Reflections"]
    outro_titles = ["JazakAllah Khair", "Share the Khair", "Allah Hafiz", "Keep Learning"]
    cta_titles = ["Subscribe Now", "Like & Share", "Join Us", "Stay Connected"]
    
    intro_img = create_dynamic_card(random.choice(intro_titles), "Daily Islamic Wisdom", "intro.jpg", "intro")
    outro_img = create_dynamic_card(random.choice(outro_titles), "Share this video", "outro.jpg", "outro")
    cta_img = create_dynamic_card(random.choice(cta_titles), "@SawajStudio", "cta.jpg", "cta")
    
    ass_file = create_dynamic_ass(segs, audio_dur)
    
    print("--- 6. Rendering Final Video ---")
    final_out = TEMP_DIR / f"{mode}_final_output.mp4"
    
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-t", "3", "-i", intro_img,
        "-stream_loop", "-1", "-i", stock_vid,
        "-loop", "1", "-t", "3", "-i", outro_img,
        "-loop", "1", "-t", "3", "-i", cta_img,
        "-i", voice_path,
        "-filter_complex",
        f"[1:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,trim=duration={audio_dur},subtitles={ass_file}:fontsdir=fonts[main_text];"
        "[0:v]scale=1080:1920,format=yuv420p[intro];"
        "[2:v]scale=1080:1920,format=yuv420p[outro];"
        "[3:v]scale=1080:1920,format=yuv420p[cta];"
        "[intro][main_text][outro][cta]concat=n=4:v=1:a=0[v]",
        "-map", "[v]", "-map", "4:a",
        "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-c:a", "aac", "-shortest", str(final_out)
    ]
    subprocess.run(cmd, check=True)
    
    print("--- 7. GDrive Upload ---")
    try:
        upload_to_gdrive(str(final_out), mode)
    except Exception as e:
        print("GDrive Upload Error:", e)
        
    print("--- 8. Updating History to prevent duplicates ---")
    try:
        history_file = Path("engine12/state12.1/used_history1.json")
        used = []
        if history_file.exists():
            used = json.loads(history_file.read_text()).get("used_ids", [])
        
        item_id = content.get("id")
        if item_id and item_id not in used:
            used.append(item_id)
            # Keep only last 1000 to avoid huge file
            used = used[-1000:]
            history_file.write_text(json.dumps({"used_ids": used}, indent=2))
    except Exception as e:
        print("History Update Error:", e)

    return str(final_out)
