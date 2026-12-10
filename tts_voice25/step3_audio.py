import subprocess, os, asyncio, edge_tts
from config9.paths3 import TEMP_DIR
def generate_audio(segments, full_text):
    out_path = TEMP_DIR / "voiceover.mp3"
    try:
        async def _synth():
            communicate = edge_tts.Communicate(full_text, "hi-IN-MadhurNeural")
            await communicate.save(str(out_path))
        asyncio.run(_synth())
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(out_path)], text=True).strip())
    except Exception:
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", "30", "-q:a", "9", "-acodec", "libmp3lame", str(out_path)], check=True)
        dur = 30.0
    
    timings = []
    start_time = 3.0 
    time_per_seg = dur / len(segments)
    for i in range(len(segments)):
        timings.append({"start": start_time + (i * time_per_seg), "end": start_time + ((i+1) * time_per_seg)})
        
    return str(out_path), start_time + dur, timings
