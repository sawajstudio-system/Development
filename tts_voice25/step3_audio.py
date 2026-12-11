import asyncio
import subprocess
import edge_tts
from config9.paths3 import TEMP_DIR, track_used

def generate_audio(segments: list, full_narration: str) -> tuple:
    track_used("tts_voice25/step3_audio.py")
    out_path = TEMP_DIR / "voiceover.mp3"
    hindi_voice = "hi-IN-MadhurNeural"

    try:
        async def _synth():
            comm = edge_tts.Communicate(text=full_narration, voice=hindi_voice)
            await comm.save(str(out_path))

        asyncio.run(_synth())
        total_dur = float(
            subprocess.check_output(
                [
                    "ffprobe", "-v", "error",
                    "-show_entries", "format=duration",
                    "-of", "default=noprint_wrappers=1:nokey=1",
                    str(out_path),
                ],
                text=True,
            ).strip()
        )
        total_dur = max(total_dur, 6.0)
    except Exception:
        total_dur = max(12.0, float(len(full_narration.split()) * 0.45))
        subprocess.run(
            ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", str(total_dur), "-q:a", "6", "-acodec", "libmp3lame", str(out_path)],
            check=True,
        )

    segs = segments or [{"hi": "सच्ची बात"}]
    weights = [max(len((s.get("hi") or "").split()), 1) for s in segs]
    total_w = sum(weights) or len(segs)

    timings = []
    cursor = 3.0  # Starts right after 3s intro
    for w in weights:
        seg_dur = total_dur * (w / total_w)
        timings.append({"start": cursor, "end": cursor + seg_dur})
        cursor += seg_dur

    return str(out_path), cursor, timings
