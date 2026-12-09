from pathlib import Path
import subprocess


def generate_silent_audio(out_path: str, duration_sec: float = 15.0) -> str | None:
    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", str(duration_sec), str(target)],
        check=False,
    )
    return str(target) if target.exists() else None
