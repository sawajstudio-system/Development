import asyncio
import subprocess
import edge_tts
from config9.paths3 import TEMP_DIR, track_used

def _probe_dur(path_str: str) -> float:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            path_str,
        ],
        text=True,
    ).strip()
    return max(0.35, float(out))

async def _synth_all_clips(segments: list, voice: str) -> list:
    clip_files = []
    for idx, seg in enumerate(segments):
        hi_phrase = (seg.get("hi") or "सच्ची बात").strip()
        clip_path = TEMP_DIR / f"seg_voice_{idx:04d}.mp3"
        try:
            comm = edge_tts.Communicate(text=hi_phrase, voice=voice, rate="+0%")
            await comm.save(str(clip_path))
        except Exception:
            subprocess.run(
                ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", "1.1", "-q:a", "6", "-acodec", "libmp3lame", str(clip_path)],
                check=True,
            )
        clip_files.append(str(clip_path))
    return clip_files

def generate_audio(segments: list, full_narration: str) -> tuple:
    track_used("tts_voice25/step3_audio.py")
    segs = segments or [{"ar": "كلام الله", "hi": "सच्ची बात", "en": "True words"}]
    hindi_voice = "hi-IN-MadhurNeural"

    clip_paths = asyncio.run(_synth_all_clips(segs, hindi_voice))

    timings = []
    cursor = 3.0  # 3.0s Intro offset
    concat_list = TEMP_DIR / "voice_concat.txt"
    with open(concat_list, "w", encoding="utf-8") as cf:
        for cp in clip_paths:
            dur = _probe_dur(cp)
            timings.append({"start": cursor, "end": cursor + dur})
            cursor += dur
            safe_cp = cp.replace("\\", "/").replace("'", "'\\''")
            cf.write(f"file '{safe_cp}'\n")

    out_voice = TEMP_DIR / "voiceover.mp3"
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0",
            "-i", str(concat_list),
            "-ar", "44100", "-ac", "2", "-c:a", "libmp3lame", "-b:a", "192k",
            str(out_voice),
        ],
        check=True,
    )
    return str(out_voice), cursor, timings
