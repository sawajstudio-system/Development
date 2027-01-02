import asyncio
import json
import os
import random
import subprocess
from pathlib import Path
import requests


def probe_duration(path: Path) -> float:
    proc = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
        capture_output=True,
        text=True,
    )
    try:
        return float(json.loads(proc.stdout).get("format", {}).get("duration", 0.0))
    except Exception:
        return 0.0


async def _edge(text: str, out_mp3: Path, voice: str) -> bool:
    try:
        import edge_tts
        await edge_tts.Communicate(text=text, voice=voice, rate="-5%").save(str(out_mp3))
        return out_mp3.exists() and out_mp3.stat().st_size > 1000
    except Exception as e:
        print(f"EDGE_TTS_FAIL ({voice}): {e}")
        return False


def synthesize_hindi_voice(text: str, out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    raw = out_path.with_name(f"raw_{out_path.name}")
    voice = random.choice(["hi-IN-SwaraNeural", "hi-IN-MadhurNeural"])
    got = asyncio.run(_edge(text, raw, voice))
    if got:
        print(f"TTS_USED=edge_tts:{voice}")
    else:
        api_key = os.getenv("ELEVENLABS_API_KEY", "").strip()
        voice_id = (os.getenv("ELEVENLABS_VOICE_ID") or "21m00Tcm4TlvDq8ikWAM").strip()
        if api_key:
            try:
                r = requests.post(
                    f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}",
                    headers={"xi-api-key": api_key, "Content-Type": "application/json"},
                    json={"text": text, "model_id": "eleven_multilingual_v2"},
                    timeout=120,
                )
                if r.ok and len(r.content) > 1000:
                    raw.write_bytes(r.content)
                    got = True
                    print("TTS_USED=elevenlabs")
            except Exception as e:
                print(f"TTS_FAIL elevenlabs: {e}")

    if not got:
        subprocess.run(
            ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", "48", "-q:a", "6", str(raw)],
            capture_output=True,
            check=False,
        )
        print("TTS_USED=silent_fallback")

    dur = probe_duration(raw)
    if dur < 40.0:
        subprocess.run(
            ["ffmpeg", "-y", "-stream_loop", "-1", "-i", str(raw), "-t", "48", "-c:a", "libmp3lame", "-q:a", "4", str(out_path)],
            capture_output=True,
            check=False,
        )
    elif dur > 55.0:
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(raw), "-t", "52", "-c:a", "libmp3lame", "-q:a", "4", str(out_path)],
            capture_output=True,
            check=False,
        )
    else:
        out_path.write_bytes(raw.read_bytes())

    print(f"FINAL_AUDIO_DUR={probe_duration(out_path):.2f}s")
    return out_path
