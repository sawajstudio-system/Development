import subprocess, os, asyncio, edge_tts
from config9.paths3 import TEMP_DIR
def generate_audio(segments, full_narration):
    out_path = TEMP_DIR / "voiceover.mp3"
    # 1. Generate full audio
    try:
        async def _synth():
            communicate = edge_tts.Communicate(full_narration, "hi-IN-MadhurNeural")
            await communicate.save(str(out_path))
        asyncio.run(_synth())
        total_dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(out_path)], text=True).strip())
    except Exception:
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", "30", "-q:a", "9", "-acodec", "libmp3lame", str(out_path)], check=True)
        total_dur = 30.0
    
    # 2. Calculate equal timings for segments
    timings = []
    start_time = 3.0 # 3s Intro
    time_per_seg = total_dur / len(segments)
    for i in range(len(segments)):
        timings.append({"start": start_time + (i * time_per_seg), "end": start_time + ((i+1) * time_per_seg)})
        
    return str(out_path), start_time + total_dur, timings
