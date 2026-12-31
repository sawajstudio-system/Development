import subprocess
from pathlib import Path
import requests
import config

def generate_audio(text: str, out_path: str, voice: str = "en-IN-PrabhatNeural") -> str:
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    if config.ELEVENLABS_API_KEY:
        try:
            r = requests.post(
                "https://api.elevenlabs.io/v1/text-to-speech/21m00Tcm4TlvDq8ikWAM",
                headers={"xi-api-key": config.ELEVENLABS_API_KEY, "Content-Type": "application/json"},
                json={"text": text, "model_id": "eleven_multilingual_v2"},
                timeout=60,
            )
            if r.ok and len(r.content) > 1024:
                out.write_bytes(r.content)
                return str(out)
        except Exception:
            pass
    try:
        subprocess.run(["edge-tts", "--voice", voice, "--text", text,
                        "--write-media", str(out)], check=True, timeout=60)
        if out.exists() and out.stat().st_size > 512:
            return str(out)
    except Exception:
        pass
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi",
                    "-i", "anullsrc=r=44100:cl=stereo", "-t", "5", str(out)],
                   check=True)
    return str(out)
