from __future__ import annotations

import os
import random
import subprocess
from pathlib import Path
import requests
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BG_QUERIES = [
    "islamic mosque lantern dark vertical",
    "calm desert night stars aesthetic",
    "golden rays dark architecture vertical",
    "minimalist dark waves cinema",
    "serene mountains mist twilight",
]

MUSIC_QUERIES = [
    "calm ambient pad",
    "soft meditation drone",
    "acoustic oud ambient",
    "peaceful piano atmosphere",
]

FONT_POOL = {
    "devanagari": [
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf",
    ],
    "arabic": [
        "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf",
    ],
    "latin": [
        "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ],
}

FONT_DOWNLOAD_URLS = {
    "devanagari": "https://github.com/google/fonts/raw/main/ofl/notosansdevanagari/NotoSansDevanagari%5Bwdth%2Cwght%5D.ttf",
    "arabic": "https://github.com/google/fonts/raw/main/ofl/notonaskharabic/NotoNaskhArabic%5Bwght%5D.ttf",
    "latin": "https://github.com/google/fonts/raw/main/ofl/notosans/NotoSans%5Bwdth%2Cwght%5D.ttf",
}


def pick_font(script: str, size: int, cache_dir: Path) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    cache_dir.mkdir(parents=True, exist_ok=True)
    candidates = [p for p in FONT_POOL.get(script, []) if Path(p).exists() and Path(p).stat().st_size > 10000]
    cached = sorted(cache_dir.glob(f"{script}_*.ttf"))
    candidates.extend(str(p) for p in cached if p.stat().st_size > 10000)

    if candidates:
        chosen = random.choice(candidates)
        try:
            print(f"FONT_USED[{script}]={Path(chosen).name}")
            return ImageFont.truetype(chosen, size=size)
        except Exception:
            pass

    url = FONT_DOWNLOAD_URLS.get(script)
    if url:
        dst = cache_dir / f"{script}_{random.randint(1000, 9999)}.ttf"
        try:
            r = requests.get(url, timeout=30)
            if r.ok and len(r.content) > 10000:
                dst.write_bytes(r.content)
                print(f"FONT_DL[{script}]={dst.name}")
                return ImageFont.truetype(str(dst), size=size)
        except Exception as e:
            print(f"FONT_DL_FAIL[{script}]: {e}")

    return ImageFont.load_default()


def fetch_fresh_background(work_dir: Path, idx: int) -> Image.Image:
    work_dir.mkdir(parents=True, exist_ok=True)
    query = random.choice(BG_QUERIES)
    pk = os.getenv("PEXELS_API_KEY", "").strip()
    if pk:
        try:
            r = requests.get(
                "https://api.pexels.com/v1/search",
                headers={"Authorization": pk},
                params={"query": query, "orientation": "portrait", "per_page": 6, "page": random.randint(1, 3)},
                timeout=20,
            )
            photos = r.json().get("photos", []) if r.ok else []
            if photos:
                url = random.choice(photos).get("src", {}).get("large2x") or photos[0].get("src", {}).get("large")
                if url:
                    p = work_dir / f"bg_{idx}_{random.randint(100,999)}.jpg"
                    p.write_bytes(requests.get(url, timeout=35).content)
                    print(f"SHORT_BG_PHOTO_OK idx={idx} query='{query}'")
                    return Image.open(p).convert("RGB").resize((1080, 1920)).filter(ImageFilter.GaussianBlur(radius=6))
        except Exception as e:
            print(f"SHORT_BG_FAIL: {e}")

    try:
        seed = random.randint(10000, 999999)
        prompt = requests.utils.quote(f"{query}, ott cinema lighting, moody dark, ultra clean")
        url = f"https://image.pollinations.ai/prompt/{prompt}?width=1080&height=1920&seed={seed}&nologo=true"
        r = requests.get(url, timeout=40)
        if r.ok and len(r.content) > 8000:
            p = work_dir / f"bg_ai_{idx}_{seed}.jpg"
            p.write_bytes(r.content)
            print(f"SHORT_BG_AI_OK idx={idx} seed={seed}")
            return Image.open(p).convert("RGB").resize((1080, 1920)).filter(ImageFilter.GaussianBlur(radius=5))
    except Exception as e:
        print(f"SHORT_BG_AI_FAIL: {e}")

    c1 = (random.randint(8, 22), random.randint(10, 24), random.randint(18, 38))
    c2 = (random.randint(24, 55), random.randint(16, 38), random.randint(36, 72))
    img = Image.new("RGB", (1080, 1920), c1)
    draw = ImageDraw.Draw(img)
    for y in range(1920):
        t = y / 1920.0
        draw.line(
            [(0, y), (1080, y)],
            fill=(int(c1[0] + (c2[0] - c1[0]) * t), int(c1[1] + (c2[1] - c1[1]) * t), int(c1[2] + (c2[2] - c1[2]) * t)),
        )
    print(f"SHORT_BG_GRAD_OK idx={idx}")
    return img.filter(ImageFilter.GaussianBlur(radius=4))


def fetch_fresh_music(out_mp3: Path, duration_sec: float) -> Path:
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    key = os.getenv("FREESOUND_API_KEY", "").strip()
    query = random.choice(MUSIC_QUERIES)
    if key:
        try:
            r = requests.get(
                "https://freesound.org/apiv2/search/text/",
                params={"query": query, "token": key, "page_size": 8, "filter": "duration:[20 TO 300]"},
                timeout=20,
            )
            hits = r.json().get("results", []) if r.ok else []
            if hits:
                pick = random.choice(hits)
                sr = requests.get(f"https://freesound.org/apiv2/sounds/{pick['id']}/", params={"token": key}, timeout=20)
                url = (sr.json().get("previews") or {}).get("preview-hq-mp3") if sr.ok else None
                if url:
                    raw = out_mp3.with_name(f"fs_{pick['id']}.mp3")
                    raw.write_bytes(requests.get(url, timeout=45).content)
                    fade_out = max(1.0, duration_sec - 2.5)
                    subprocess.run(
                        [
                            "ffmpeg", "-y", "-stream_loop", "-1", "-i", str(raw),
                            "-t", f"{duration_sec:.2f}",
                            "-af", f"afade=t=in:st=0:d=2,afade=t=out:st={fade_out:.2f}:d=2.5",
                            "-c:a", "libmp3lame", "-q:a", "4", str(out_mp3),
                        ],
                        capture_output=True, check=False,
                    )
                    if out_mp3.exists() and out_mp3.stat().st_size > 1000:
                        print(f"SHORT_BGM=freesound:{pick['id']}")
                        return out_mp3
        except Exception as e:
            print(f"SHORT_BGM_FS_FAIL: {e}")

    base_hz = random.choice([110, 130.81, 146.83, 164.81, 196.0])
    fifth_hz = base_hz * 1.498
    fade_out = max(1.0, duration_sec - 2.5)
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", f"sine=frequency={base_hz}:sample_rate=44100",
            "-f", "lavfi", "-i", f"sine=frequency={fifth_hz}:sample_rate=44100",
            "-filter_complex",
            f"[0:a][1:a]amix=inputs=2:weights=0.6 0.4,lowpass=f=420,afade=t=in:st=0:d=2.5,afade=t=out:st={fade_out:.2f}:d=2.5",
            "-t", f"{duration_sec:.2f}", "-c:a", "libmp3lame", "-q:a", "5", str(out_mp3),
        ],
        capture_output=True, check=False,
    )
    print(f"SHORT_BGM=synth:{base_hz}Hz")
    return out_mp3


def mix_voice_and_bgm(voice_path: Path, bgm_path: Path, out_path: Path, duration_sec: float, bgm_vol: float = 0.14) -> Path:
    if not voice_path.exists() or voice_path.stat().st_size < 500:
        return bgm_path
    if not bgm_path.exists() or bgm_path.stat().st_size < 500:
        return voice_path
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(voice_path), "-stream_loop", "-1", "-i", str(bgm_path),
            "-filter_complex",
            f"[0:a]apad,atrim=0:{duration_sec:.2f},volume=1.15[v];"
            f"[1:a]atrim=0:{duration_sec:.2f},volume={bgm_vol}[m];"
            f"[v][m]amix=inputs=2:duration=first:dropout_transition=2[out]",
            "-map", "[out]", "-c:a", "aac", "-b:a", "128k", str(out_path),
        ],
        capture_output=True, check=False,
    )
    return out_path if out_path.exists() and out_path.stat().st_size > 500 else voice_path


def fetch_fresh_background_image(work_dir: Path, idx: int):
    res = fetch_fresh_background(work_dir, idx)
    return res[0] if isinstance(res, tuple) else res
