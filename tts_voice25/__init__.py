import asyncio
import edge_tts
from config9.paths3 import TEMP_DIR
import subprocess
import os

def synthesize_online(script, language="hi", mode="story", offline_allowed=False):
    text = script.get("hindi_narration", "इस्लामी वीडियो")
    out_path = TEMP_DIR / "voiceover.mp3"
    
    async def _synth():
        communicate = edge_tts.Communicate(text, "hi-IN-MadhurNeural")
        await communicate.save(str(out_path))

    for attempt in range(3):
        try:
            asyncio.run(_synth())
            if out_path.exists() and out_path.stat().st_size > 1000:
                return str(out_path)
        except Exception:
            pass
    
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", "30", "-q:a", "9", "-acodec", "libmp3lame", str(out_path)], check=True)
    return str(out_path)
