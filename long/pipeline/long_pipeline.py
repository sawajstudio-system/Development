import asyncio
import json
import os
import random
import subprocess
from pathlib import Path
import requests
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from core.config import load_config
from core.gdrive_pull import get_part_clip
from core.typing_2w import two_word_typing_steps
from core.upload import upload_long


def _probe_dur(p: Path) -> float:
    proc = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(p)],
        capture_output=True, text=True,
    )
    try:
        return float(json.loads(proc.stdout).get("format", {}).get("duration", 0.0))
    except Exception:
        return 0.0


async def _tts(text: str, mp3: Path) -> bool:
    try:
        import edge_tts
        await edge_tts.Communicate(text=text, voice=random.choice(["hi-IN-SwaraNeural", "hi-IN-MadhurNeural"]), rate="-5%").save(str(mp3))
        return mp3.exists() and mp3.stat().st_size > 1000
    except Exception:
        return False


def _norm(src: Path, dst: Path, max_sec: float) -> Path:
    vf = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=24,format=yuv420p"
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(src), "-t", f"{max_sec:.2f}", "-vf", vf, "-c:v", "libx264", "-preset", "fast", "-crf", "23", "-an", str(dst)],
        capture_output=True, check=False,
    )
    return dst


def _build_chapter(idx: int, title: str, ar: str, hi: str, en: str, dur: float, work: Path, bgm_vol: float) -> Path:
    bg = Image.new("RGB", (1080, 1920), (random.randint(8, 20), random.randint(10, 24), random.randint(18, 38)))
    pk = os.getenv("PEXELS_API_KEY", "").strip()
    if pk:
        try:
            r = requests.get("https://api.pexels.com/v1/search", headers={"Authorization": pk}, params={"query": "islamic dark architecture", "orientation": "portrait", "per_page": 5, "page": random.randint(1, 3)}, timeout=20)
            photos = r.json().get("photos", []) if r.ok else []
            if photos:
                url = random.choice(photos).get("src", {}).get("large")
                if url:
                    p = work / f"bg_{idx}.jpg"
                    p.write_bytes(requests.get(url, timeout=30).content)
                    bg = Image.open(p).convert("RGB").resize((1080, 1920)).filter(ImageFilter.GaussianBlur(radius=6))
        except Exception:
            pass

    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 48) if Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf").exists() else ImageFont.load_default()
    steps = two_word_typing_steps(hi, dur, fps=4)
    fdir = work / f"ch_{idx}"
    fdir.mkdir(parents=True, exist_ok=True)
    lines = []
    for i, st in enumerate(steps):
        im = bg.copy()
        dr = ImageDraw.Draw(im)
        dr.rounded_rectangle([64, 520, 1016, 1380], radius=28, fill=(12, 16, 28))
        dr.text((100, 560), f"Sawaj Studio • {title}", font=font, fill=(250, 204, 21))
        dr.text((100, 680), f"AR: {ar}", font=font, fill=(56, 189, 248))
        x = 100
        for w, col in st["items"][:2]:
            dr.text((x, 840), w, font=font, fill=col)
            x += 260
        dr.text((100, 1040), f"EN: {en}", font=font, fill=(74, 222, 128))
        fp = fdir / f"f_{i:04d}.png"
        im.save(fp)
        lines.append(f"file '{fp.resolve()}'")
        lines.append(f"duration {st['repeat'] / 4:.3f}")
    if lines:
        lines.append(f"file '{(fdir / f'f_{len(steps)-1:04d}.png').resolve()}'")
    lp = fdir / "list.txt"
    lp.write_text("\n".join(lines) + "\n", encoding="utf-8")

    raw_mp3 = work / f"v_{idx}.mp3"
    if not asyncio.run(_tts(f"{title}. {hi}. {en}", raw_mp3)):
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", f"{dur:.2f}", "-q:a", "5", str(raw_mp3)], capture_output=True, check=False)

    hz = random.choice([110, 130.81, 146.83, 196.0])
    out_mp4 = work / f"ch_{idx}.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lp),
            "-i", str(raw_mp3),
            "-f", "lavfi", "-i", f"sine=frequency={hz}:sample_rate=44100",
            "-filter_complex", f"[1:a]apad,atrim=0:{dur:.2f},volume=1.15[v];[2:a]atrim=0:{dur:.2f},volume={bgm_vol}[m];[v][m]amix=inputs=2:duration=first[a]",
            "-map", "0:v", "-map", "[a]", "-t", f"{dur:.2f}",
            "-vf", "scale=1080:1920,fps=24,format=yuv420p",
            "-c:v", "libx264", "-preset", "fast", "-crf", "23", "-c:a", "aac", "-b:a", "128k", str(out_mp4),
        ],
        capture_output=True, check=False,
    )
    return out_mp4


def run_long(topic: str = "Sawaj Studio") -> str:
    cfg = load_config()
    out_dir = Path(cfg.get("project", {}).get("output_dir", "long/output"))
    work = out_dir / "work"
    work.mkdir(parents=True, exist_ok=True)
    bgm_vol = float(cfg.get("voice", {}).get("bgm_volume", 0.14))

    parts = []
    for part, max_s in [("intro", 6.0), ("engage", 5.0), ("outro", 5.0)]:
        raw = get_part_clip(part, work / f"raw_{part}.mp4")
        if raw:
            norm = _norm(raw, work / f"norm_{part}.mp4", max_s)
            if part == "intro":
                parts.append(norm)

    chapters = [
        ("Chapter 1", "إنما الأعمال بالنيات", "सच्ची नीयत से अमल", "Intentions shape deeds", 65.0),
        ("Chapter 2", "عجبا لأمر المؤمن", "सब्र और शुक्र की ताक़त", "Patience and gratitude", 75.0),
        ("Chapter 3", "حسن الخلق", "अच्छे अख़लाक़ का असर", "Good character endures", 70.0),
    ]
    for i, (t, ar, hi, en, d) in enumerate(chapters, 1):
        parts.append(_build_chapter(i, t, ar, hi, en, d, work, bgm_vol))
        if i == 2 and (work / "norm_engage.mp4").exists():
            parts.append(work / "norm_engage.mp4")
    if (work / "norm_outro.mp4").exists():
        parts.append(work / "norm_outro.mp4")

    concat_p = work / "concat.txt"
    concat_p.write_text("\n".join(f"file '{p.resolve()}'" for p in parts if p.exists()) + "\n", encoding="utf-8")
    final_mp4 = out_dir / "sawaj_studio_long.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_p), "-c:v", "libx264", "-preset", "fast", "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", str(final_mp4)],
        capture_output=True, check=False,
    )
    print(f"FINAL_LONG_DUR={_probe_dur(final_mp4):.2f}s")
    status = upload_long(final_mp4)
    token = os.getenv("TELEGRAM_API_REPORT_TOKEN", "").strip()
    chat = os.getenv("TELEGRAM_API_REPORT_CHAT_ID", "").strip()
    if token and chat:
        requests.post(f"https://api.telegram.org/bot{token}/sendMessage", json={"chat_id": chat, "text": f"[Sawaj Studio LONG] {status}"}, timeout=30)
    return status
