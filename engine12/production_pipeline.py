import os
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from config9.paths3 import TEMP_DIR
from islamic_data18.get_hadith_fetching3 import fetch_daily_islamic_content
from ai_text6.base2 import generate_script_bundle
from tts_voice25 import synthesize_online
from stock_media23 import fetch_online_media
from gdrive_upload15.gdrive_upload_worker5 import upload_to_gdrive

def create_text_overlay(script):
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    try:
        f_ar = ImageFont.truetype("fonts/NotoSansArabic-Bold.ttf", 60)
        f_hi = ImageFont.truetype("fonts/NotoSansDevanagari-Bold.ttf", 55)
        f_en = ImageFont.truetype("fonts/NotoSans-Bold.ttf", 50)
    except:
        f_ar = f_hi = f_en = ImageFont.load_default()

    dot_green = (0, 255, 0)
    dot_pink = (255, 20, 147)
    dot_yellow = (255, 215, 0)
    
    segments = script.get("segments", [])
    y_offset = 800 

    for seg in segments[:3]:
        ar = seg.get("ar", "")
        hi = seg.get("hi", "")
        en = seg.get("en", "")

        # अरबी लाइन (हरा डॉट)
        if ar:
            draw.ellipse((80, y_offset + 15, 110, y_offset + 45), fill=dot_green)
            draw.text((130, y_offset), ar, font=f_ar, fill=(255, 255, 255))
            y_offset += 90
        
        # हिंदी लाइन (गुलाबी डॉट)
        if hi:
            draw.ellipse((80, y_offset + 15, 110, y_offset + 45), fill=dot_pink)
            draw.text((130, y_offset), hi, font=f_hi, fill=(255, 255, 255))
            y_offset += 90

        # इंग्लिश लाइन (पीला डॉट)
        if en:
            draw.ellipse((80, y_offset + 15, 110, y_offset + 45), fill=dot_yellow)
            draw.text((130, y_offset), en, font=f_en, fill=(255, 255, 255))
            y_offset += 110

    overlay_path = TEMP_DIR / "text_overlay.png"
    img.save(overlay_path)
    return str(overlay_path)

def run_production(mode="story"):
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    print(f"--- Starting {mode} Production ---")
    
    content = fetch_daily_islamic_content(set())
    print("Content Fetched:", content.get("reference"))
    
    script = generate_script_bundle(content, mode)
    print("Script Generated via:", script.get("provider"))
    
    voice_path = synthesize_online(script)
    print("Voiceover Generated.")
    
    overlay_path = create_text_overlay(script)
    print("Text Overlay Created.")
    
    stock_vid = fetch_online_media(script, mode, 1080, 1920, 60)
    if not os.path.exists(stock_vid) or os.path.getsize(stock_vid) < 10000:
        stock_vid = TEMP_DIR / "solid.mp4"
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x0f172a:s=1080x1920:r=30:d=15", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(stock_vid)], check=True)
    
    final_out = TEMP_DIR / f"{mode}_final_output.mp4"
    
    # FFMPEG कमांड: वीडियो + टेक्स्ट + आवाज़ को मिलाना
    cmd = [
        "ffmpeg", "-y", 
        "-stream_loop", "-1", "-i", str(stock_vid), 
        "-i", str(overlay_path), 
        "-i", str(voice_path),
        "-filter_complex", "[0:v][1:v]overlay=0:0[v]",
        "-map", "[v]", "-map", "2:a",
        "-c:v", "libx264", "-c:a", "aac", "-shortest", str(final_out)
    ]
    subprocess.run(cmd, check=True)
    print("Final Video Rendered:", final_out)

    try:
        drive_id = upload_to_gdrive(str(final_out), mode)
        print("Uploaded to GDrive, ID:", drive_id)
    except Exception as e:
        print("GDrive Upload Error:", e)
    return str(final_out)
