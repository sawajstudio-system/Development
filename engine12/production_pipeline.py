import os
import subprocess
from pathlib import Path
from config9.paths3 import TEMP_DIR
from islamic_data18.get_hadith_fetching3 import fetch_daily_islamic_content
from ai_text6.base2 import generate_script_bundle
from tts_voice25 import synthesize_online
from stock_media23 import fetch_online_media
from intro_3_to_5sec17.intro_maker_worker4 import build_dynamic_intro_card
from gdrive_upload15.gdrive_upload_worker5 import upload_to_gdrive

def run_production(mode="story"):
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    print(f"--- Starting {mode} Production ---")
    content = fetch_daily_islamic_content(set())
    script = generate_script_bundle(content, mode)
    voice_path = synthesize_online(script) # यह अब कभी क्रैश नहीं करेगा
    intro_img = build_dynamic_intro_card("prod", script, content.get("hijri", ""))
    intro_mp4 = TEMP_DIR / "intro.mp4"
    subprocess.run(["ffmpeg", "-y", "-loop", "1", "-i", str(intro_img), "-c:v", "libx264", "-t", "3", "-pix_fmt", "yuv420p", str(intro_mp4)], check=True)
    stock_vid = fetch_online_media(script, mode, 1080, 1920, 60)
    if not os.path.exists(stock_vid) or os.path.getsize(stock_vid) < 10000:
        stock_vid = TEMP_DIR / "solid.mp4"
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x0f172a:s=1080x1920:r=30:d=15", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(stock_vid)], check=True)
    final_out = TEMP_DIR / f"{mode}_final_output.mp4"
    subprocess.run(["ffmpeg", "-y", "-i", str(intro_mp4), "-i", str(stock_vid), "-i", str(voice_path), "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0[v];[2:a]apad[a]", "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-c:a", "aac", "-shortest", str(final_out)], check=True)
    try:
        drive_id = upload_to_gdrive(str(final_out), mode)
        print("Uploaded to GDrive, ID:", drive_id)
    except Exception as e:
        print("GDrive Upload Error:", e)
    return str(final_out)
