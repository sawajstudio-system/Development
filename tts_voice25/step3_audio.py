import subprocess, os, asyncio, edge_tts
from config9.paths3 import TEMP_DIR
def generate_audio(segments):
    audios, timings = [], []
    current_time = 3.0
    for i, seg in enumerate(segments):
        out_path = TEMP_DIR / f"seg_{i}.mp3"
        text = seg.get("hi_speak", "")
        try:
            async def _synth():
                communicate = edge_tts.Communicate(text, "hi-IN-MadhurNeural")
                await communicate.save(str(out_path))
            asyncio.run(_synth())
            dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(out_path)], text=True).strip())
        except Exception:
            subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", "2", "-q:a", "9", "-acodec", "libmp3lame", str(out_path)], check=True)
            dur = 2.0
        timings.append({"start": current_time, "end": current_time + dur})
        audios.append(out_path)
        current_time += dur
    concat = TEMP_DIR / "audio_list.txt"
    with open(concat, "w") as f:
        for a in audios: f.write(f"file '{a.name}'\n")
    final_audio = TEMP_DIR / "voiceover.mp3"
    subprocess.run(f"cd {TEMP_DIR} && ffmpeg -y -f concat -safe 0 -i audio_list.txt -c copy voiceover.mp3", shell=True, check=True)
    return str(final_audio), current_time, timings
