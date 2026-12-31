import subprocess
from pathlib import Path

def fetch_background_video(query: str, out_path: str,
                           width: int = 1080, height: int = 1920,
                           duration: int = 8) -> str:
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi",
         "-i", f"color=c=0x090d16:s={width}x{height}:r=30:d={duration}",
         "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(out)],
        check=True,
    )
    return str(out)
