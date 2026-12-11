import asyncio
import re
import subprocess
import edge_tts
from config9.paths3 import TEMP_DIR, track_used
from hindi16.hindi_tts_config5 import get_hindi_voice_settings

def _segment_weight(seg: dict) -> float:
    hi = (seg or {}).get("hi", "")
    words = [w for w in hi.split() if w]
    pause_bonus = 0.25 if re.search(r"[।.?!,]", hi) else 0.0
    return max(1.0, float(len(words)) + pause_bonus)

def generate_audio(segments: list, full_narration: str) -> tuple:
    track_used("tts_voice25/step3_audio.py")
    out_path = TEMP_DIR / "voiceover.mp3"
    cfg = get_hindi_voice_settings()
    voice_name = "hi-IN-MadhurNeural"
    rate = cfg.get("rate", "+0%")
    pitch = cfg.get("pitch", "+0Hz")

    try:
        async def _synth():
            comm = edge_tts.Communicate(text=full_narration, voice=voice_name, rate=rate, pitch=pitch)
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
        total_dur = max(12.0, float(len((full_narration or "").split()) * 0.45))
        subprocess.run(
            ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", str(total_dur), "-q:a", "6", "-acodec", "libmp3lame", str(out_path)],
            check=True,
        )

    segs = segments or [{"hi": "सच्ची बात"}]
    weights = [_segment_weight(s) for s in segs]
    total_w = sum(weights) or float(len(segs))

    timings = []
    cursor = 3.0
    for w in weights:
        dur_i = total_dur * (w / total_w)
        timings.append({"start": cursor, "end": cursor + dur_i})
        cursor += dur_i

    return str(out_path), cursor, timings
