import os
import random
import subprocess
from pathlib import Path
import requests

SFX_QUERIES = [
    "cinematic sub drop intro",
    "futuristic whoosh logo",
    "clean synth pulse",
]


def _trim_1_to_4(src_mp3: Path, dst_mp3: Path) -> Path:
    cmd = [
        "ffmpeg", "-y",
        "-ss", "1", "-t", "3",
        "-i", str(src_mp3),
        "-c:a", "libmp3lame", "-q:a", "4",
        str(dst_mp3),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0 or not dst_mp3.exists() or dst_mp3.stat().st_size == 0:
        subprocess.run(
            ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", "3", "-q:a", "9", str(dst_mp3)],
            capture_output=True, check=False,
        )
    return dst_mp3


def _download_sfx(raw_mp3: Path) -> bool:
    key = os.getenv("FREESOUND_API_KEY", "").strip()
    if not key:
        return False
    try:
        q = random.choice(SFX_QUERIES)
        r = requests.get(
            "https://freesound.org/apiv2/search/text/",
            params={"query": q, "token": key, "page_size": 3},
            timeout=20,
        )
        hits = r.json().get("results", []) if r.ok else []
        if not hits:
            return False
        sid = random.choice(hits)["id"]
        sr = requests.get(f"https://freesound.org/apiv2/sounds/{sid}/", params={"token": key}, timeout=20)
        url = sr.json().get("previews", {}).get("preview-hq-mp3") if sr.ok else None
        if url:
            raw_mp3.write_bytes(requests.get(url, timeout=45).content)
            print("TTS_USED=freesound_sfx")
            return True
    except Exception as e:
        print(f"TTS_FAIL freesound: {e}")
    return False


def synthesize_voice(text: str, out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    raw_path = out_path.with_name(f"raw_{out_path.name}")
    api_key = os.getenv("ELEVENLABS_API_KEY", "").strip()
    voice_id = (os.getenv("ELEVENLABS_VOICE_ID") or "21m00Tcm4TlvDq8ikWAM").strip()

    got_audio = False
    if api_key:
        try:
            r = requests.post(
                f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}",
                headers={"xi-api-key": api_key, "Content-Type": "application/json"},
                json={"text": text, "model_id": "eleven_multilingual_v2"},
                timeout=120,
            )
            if r.ok and len(r.content) > 1000:
                raw_path.write_bytes(r.content)
                print("TTS_USED=elevenlabs")
                got_audio = True
        except Exception as e:
            print(f"TTS_FAIL elevenlabs: {e}")

    if not got_audio:
        got_audio = _download_sfx(raw_path)

    if not got_audio:
        subprocess.run(
            ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", "5", "-q:a", "9", str(raw_path)],
            capture_output=True, check=False,
        )
        print("TTS_USED=silent_fallback")

    trimmed = _trim_1_to_4(raw_path, out_path)
    if raw_path.exists():
        raw_path.unlink()
    return trimmed
