import asyncio
import edge_tts
from config9.paths3 import TEMP_DIR
import subprocess
import os

def synthesize_online(script, language="hi", mode="story", offline_allowed=False):
    text = script.get("hindi_narration", "इस्लामी वीडियो")
    out_path = TEMP_DIR / "voiceover.mp3"
    
    # माइक्रोसॉफ्ट सर्वर पर बार-बार कोशिश करने का लॉजिक
    async def _synth():
        communicate = edge_tts.Communicate(text, "hi-IN-MadhurNeural")
        await communicate.save(str(out_path))

    max_retries = 3
    for attempt in range(max_retries):
        try:
            asyncio.run(_synth())
            if out_path.exists() and out_path.stat().st_size > 1000:
                print(f"✅ Voiceover generated successfully.")
                return str(out_path)
        except Exception as e:
            print(f"⚠️ Attempt {attempt+1} failed: {e}")
    
    # अगर तीनों बार फेल हो जाए, तो खाली (Silent) ऑडियो बनाओ ताकि वीडियो रुके नहीं
    print("❌ TTS Failed completely. Generating silent audio fallback...")
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", "30", "-q:a", "9", "-acodec", "libmp3lame", str(out_path)], check=True)
    return str(out_path)
