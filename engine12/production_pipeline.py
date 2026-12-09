import os
import subprocess
import requests
import asyncio
import edge_tts
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from config9.paths3 import TEMP_DIR
from islamic_data18.get_hadith_fetching3 import fetch_daily_islamic_content
from ai_text6.base2 import generate_script_bundle
from gdrive_upload15.gdrive_upload_worker5 import upload_to_gdrive

# 1. PREMIUM TTS: ElevenLabs -> Edge-TTS (No silent fallback)
def generate_premium_voice(text):
    out_path = TEMP_DIR / "voiceover.mp3"
    el_key = os.getenv("ELEVENLABS_API_KEY")
    el_voice = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM") # Default Rachel voice if ID missing
    
    if el_key:
        try:
            print("Trying ElevenLabs (Premium)...")
            url = f"https://api.elevenlabs.io/v1/text-to-speech/{el_voice}"
            headers = {"Accept": "audio/mpeg", "Content-Type": "application/json", "xi-api-key": el_key}
            data = {"text": text, "model_id": "eleven_multilingual_v2", "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}
            response = requests.post(url, json=data, headers=headers, timeout=60)
            if response.status_code == 200:
                out_path.write_bytes(response.content)
                return str(out_path)
            else:
                print(f"ElevenLabs failed: {response.text}")
        except Exception as e:
            print(f"ElevenLabs Error: {e}")

    print("Falling back to Edge-TTS (High Quality)...")
    async def _synth():
        communicate = edge_tts.Communicate(text, "hi-IN-MadhurNeural")
        await communicate.save(str(out_path))
    asyncio.run(_synth())
    if out_path.exists() and out_path.stat().st_size > 1000:
        return str(out_path)
    raise RuntimeError("Voice generation failed completely. (No Offline mode allowed).")

# 2. PREMIUM STOCK VIDEO: Pexels
def fetch_premium_stock_video():
    out_path = TEMP_DIR / "stock_video.mp4"
    api_key = os.getenv("PEXELS_API_KEY")
    if not api_key:
        raise RuntimeError("PEXELS_API_KEY is missing!")
    
    headers = {"Authorization": api_key}
    # Search for premium Islamic architecture
    url = "https://api.pexels.com/videos/search?query=mosque+islamic+architecture&orientation=portrait&per_page=5"
    resp = requests.get(url, headers=headers, timeout=30)
    if resp.status_code == 200:
        videos = resp.json().get("videos", [])
        for vid in videos:
            for vfile in vid.get("video_files", []):
                if vfile.get("width", 0) >= 1080:
                    vid_url = vfile["link"]
                    v_resp = requests.get(vid_url, stream=True)
                    with open(out_path, 'wb') as f:
                        for chunk in v_resp.iter_content(chunk_size=1024*1024):
                            f.write(chunk)
                    return str(out_path)
    raise RuntimeError("Could not download premium stock video from Pexels.")

# 3. CREATE CARDS (Intro, Outro, CTA, Text Overlay)
def create_image_card(title, subtitle, filename):
    img = Image.new("RGB", (1080, 1920), (15, 23, 42)) # Dark premium background
    draw = ImageDraw.Draw(img)
    # Use default or downloaded fonts
    try:
        f_title = ImageFont.truetype("fonts/NotoSansDevanagari-Bold.ttf", 80)
        f_sub = ImageFont.truetype("fonts/NotoSans-Bold.ttf", 50)
    except:
        f_title = f_sub = ImageFont.load_default()
    
    draw.text((540, 800), title, font=f_title, fill=(255, 215, 0), anchor="mm")
    draw.text((540, 950), subtitle, font=f_sub, fill=(255, 255, 255), anchor="mm")
    path = TEMP_DIR / filename
    img.save(path)
    return str(path)

def create_text_overlay(script):
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    try:
        f_ar = ImageFont.truetype("fonts/NotoSansArabic-Bold.ttf", 65)
        f_hi = ImageFont.truetype("fonts/NotoSansDevanagari-Bold.ttf", 60)
        f_en = ImageFont.truetype("fonts/NotoSans-Bold.ttf", 55)
    except:
        f_ar = f_hi = f_en = ImageFont.load_default()

    y_offset = 800 
    for seg in script.get("segments", [])[:3]:
        ar, hi, en = seg.get("ar", ""), seg.get("hi", ""), seg.get("en", "")
        if ar:
            draw.ellipse((80, y_offset + 15, 110, y_offset + 45), fill=(0, 255, 0))
            draw.text((130, y_offset), ar, font=f_ar, fill=(255, 255, 255)); y_offset += 100
        if hi:
            draw.ellipse((80, y_offset + 15, 110, y_offset + 45), fill=(255, 20, 147))
            draw.text((130, y_offset), hi, font=f_hi, fill=(255, 255, 255)); y_offset += 100
        if en:
            draw.ellipse((80, y_offset + 15, 110, y_offset + 45), fill=(255, 215, 0))
            draw.text((130, y_offset), en, font=f_en, fill=(255, 255, 255)); y_offset += 120
    
    path = TEMP_DIR / "overlay.png"
    img.save(path)
    return str(path)

def run_production(mode="story"):
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    print("--- 1. Fetching Content ---")
    content = fetch_daily_islamic_content(set())
    
    print("--- 2. Generating AI Script ---")
    script = generate_script_bundle(content, mode)
    
    print("--- 3. Generating Premium Voice ---")
    voice_path = generate_premium_voice(script.get("hindi_narration", ""))
    
    print("--- 4. Downloading Stock Video ---")
    stock_vid = fetch_premium_stock_video()
    
    print("--- 5. Creating Visual Cards & Overlays ---")
    intro_img = create_image_card("Sawaj Studio", "Daily Islamic Wisdom", "intro.jpg")
    outro_img = create_image_card("JazakAllah Khair", "Share this video", "outro.jpg")
    cta_img = create_image_card("Subscribe Now", "@SawajStudio", "cta.jpg")
    overlay_img = create_text_overlay(script)

    print("--- 6. Rendering Final Video ---")
    final_out = TEMP_DIR / f"{mode}_final_output.mp4"
    
    # FFMPEG: Intro (3s) + Main Video + Text + Outro (3s) + CTA (3s) + Audio
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-t", "3", "-i", intro_img,
        "-stream_loop", "-1", "-i", stock_vid,
        "-i", overlay_img,
        "-loop", "1", "-t", "3", "-i", outro_img,
        "-loop", "1", "-t", "3", "-i", cta_img,
        "-i", voice_path,
        "-filter_complex",
        # Main video needs to match audio length, then concat everything
        "[1:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,trim=duration=30[main];"
        "[main][2:v]overlay=0:0[main_text];"
        "[0:v]scale=1080:1920,format=yuv420p[intro];"
        "[3:v]scale=1080:1920,format=yuv420p[outro];"
        "[4:v]scale=1080:1920,format=yuv420p[cta];"
        "[intro][main_text][outro][cta]concat=n=4:v=1:a=0[v]",
        "-map", "[v]", "-map", "5:a",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-c:a", "aac", "-shortest", str(final_out)
    ]
    subprocess.run(cmd, check=True)
    print("Video Successfully Rendered!")

    print("--- 7. Uploading to GDrive ---")
    try:
        drive_id = upload_to_gdrive(str(final_out), mode)
        print("GDrive Upload Success, ID:", drive_id)
    except Exception as e:
        print("GDrive Upload Error:", e)
        
    return str(final_out)
