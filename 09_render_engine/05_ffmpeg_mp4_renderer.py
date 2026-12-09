from pathlib import Path
import subprocess


def render_mp4_with_ffmpeg(bg_file: str | None, voice_file: str | None, out_path: str, width: int, height: int, fps: int, duration: float, crf: int = 22) -> bool:
    cmd = ["ffmpeg", "-y"]
    if bg_file and Path(bg_file).exists():
        cmd.extend(["-stream_loop", "-1", "-i", str(bg_file)])
    else:
        cmd.extend(["-f", "lavfi", "-i", f"color=c=0x101820:s={width}x{height}:r={fps}:d={duration}"])
    if voice_file and Path(voice_file).exists():
        cmd.extend(["-i", str(voice_file)])
    else:
        cmd.extend(["-f", "lavfi", "-i", f"anullsrc=r=44100:cl=stereo:d={duration}"])
    cmd.extend([
        "-vf", f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},fps={fps}",
        "-t", str(duration), "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf),
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(out_path),
    ])
    proc = subprocess.run(cmd, capture_output=True, text=True)
    return proc.returncode == 0 and Path(out_path).exists()
