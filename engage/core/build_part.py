import random, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def build_part_clip(out_mp4: Path, duration_sec: float = 4.0) -> Path:
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGB", (1080, 1920), (14, 16, 28))
    dr = ImageDraw.Draw(im)
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 72) if Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf").exists() else ImageFont.load_default()
    dr.rounded_rectangle([90, 760, 990, 1160], radius=36, fill=(22, 26, 44))
    dr.text((140, 840), "Like • Share • Sub", font=font, fill=random.choice([(74, 222, 128), (250, 204, 21), (56, 189, 248)]))
    fp = out_mp4.parent / "engage.png"
    im.save(fp)
    hz = random.choice([110, 130.81, 146.83, 196.0])
    subprocess.run(["ffmpeg", "-y", "-loop", "1", "-i", str(fp), "-f", "lavfi", "-i", f"sine=frequency={hz}:sample_rate=44100", "-t", f"{duration_sec:.2f}", "-vf", "scale=1080:1920,fps=24,format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "23", "-c:a", "aac", "-b:a", "128k", "-shortest", str(out_mp4)], capture_output=True, check=False)
    return out_mp4
