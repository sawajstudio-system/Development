import os
import random
import re
import subprocess
from pathlib import Path
import requests

PALETTES = [("0x090d16", "0x38bdf8"), ("0x14070a", "0xe50914"), ("0x0b0f17", "0xf59e0b")]


def _safe_text(s: str) -> str:
    s = re.sub(r"[^A-Za-z0-9 #/.-]", "", s).strip()
    return (s[:46] or "Sawaj Studio").replace(":", " ").replace("'", "")


def _download_bg_media(out_dir: Path, query: str) -> tuple[Path | None, str]:
    pk = os.getenv("PEXELS_API_KEY", "").strip()
    if pk:
        try:
            r = requests.get(
                "https://api.pexels.com/videos/search",
                headers={"Authorization": pk},
                params={"query": query, "orientation": "portrait", "per_page": 5},
                timeout=30,
            )
            vids = r.json().get("videos", []) if r.ok else []
            if vids:
                mp4 = next((f["link"] for f in random.choice(vids).get("video_files", []) if f.get("file_type") == "video/mp4"), None)
                if mp4:
                    p = out_dir / "bg_pexels.mp4"
                    p.write_bytes(requests.get(mp4, timeout=60).content)
                    print("MEDIA_USED=pexels")
                    return p, "video"
        except Exception as e:
            print(f"MEDIA_FAIL pexels: {e}")

    bx = os.getenv("PIXABAY_API_KEY", "").strip()
    if bx:
        try:
            r = requests.get("https://pixabay.com/api/videos/", params={"key": bx, "q": query, "per_page": 5}, timeout=30)
            hits = r.json().get("hits", []) if r.ok else []
            if hits:
                url = random.choice(hits).get("videos", {}).get("medium", {}).get("url")
                if url:
                    p = out_dir / "bg_pixabay.mp4"
                    p.write_bytes(requests.get(url, timeout=60).content)
                    print("MEDIA_USED=pixabay")
                    return p, "video"
        except Exception as e:
            print(f"MEDIA_FAIL pixabay: {e}")

    ck = os.getenv("COVERR_API_KEY", "").strip()
    if ck:
        try:
            r = requests.get(
                "https://api.coverr.co/videos",
                headers={"Authorization": f"Bearer {ck}"},
                params={"query": query, "page_size": 3},
                timeout=30,
            )
            hits = r.json().get("hits", []) if r.ok else []
            if hits:
                url = random.choice(hits).get("urls", {}).get("mp4")
                if url:
                    p = out_dir / "bg_coverr.mp4"
                    p.write_bytes(requests.get(url, timeout=60).content)
                    print("MEDIA_USED=coverr")
                    return p, "video"
        except Exception as e:
            print(f"MEDIA_FAIL coverr: {e}")

    try:
        headers = {}
        pol_k = os.getenv("POLLINATIONS_API_KEY", "").strip()
        if pol_k:
            headers["Authorization"] = f"Bearer {pol_k}"
        seed = random.randint(1000, 999999)
        url = f"https://image.pollinations.ai/prompt/sawaj%20studio%20like%20subscribe%20dark%20neon%20vertical?width=1080&height=1920&seed={seed}&nologo=true"
        r = requests.get(url, headers=headers, timeout=45)
        if r.ok and len(r.content) > 5000:
            p = out_dir / "bg_pollinations.jpg"
            p.write_bytes(r.content)
            print("MEDIA_USED=pollinations")
            return p, "image"
    except Exception as e:
        print(f"MEDIA_FAIL pollinations: {e}")

    print("MEDIA_USED=fallback_color")
    return None, "color"


def build_engage_video(audio_path: Path, output_mp4: Path, headline: str, main_cta: str, sub_cta: str, query: str) -> Path:
    output_mp4.parent.mkdir(parents=True, exist_ok=True)
    bg_path, bg_type = _download_bg_media(output_mp4.parent, query=query)
    bg_hex, accent_hex = random.choice(PALETTES)
    has_audio = audio_path.exists() and audio_path.stat().st_size > 200
    brand = _safe_text("Sawaj Studio")
    badges = _safe_text("LIKE  SUBSCRIBE  COMMENT  FOLLOW")
    line1 = _safe_text(main_cta)
    line2 = _safe_text(sub_cta)
    vf = (
        "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
        "eq=brightness=-0.14:contrast=1.2:saturation=1.25,"
        "fade=t=in:st=0:d=0.3,fade=t=out:st=2.7:d=0.3,"
        f"drawtext=text='{brand}':fontcolor=white:fontsize=82:x=(w-text_w)/2:y=(h-text_h)/2-150,"
        f"drawtext=text='{badges}':fontcolor={accent_hex}:fontsize=38:x=(w-text_w)/2:y=(h-text_h)/2-35,"
        f"drawtext=text='{line1}':fontcolor=white:fontsize=40:x=(w-text_w)/2:y=(h-text_h)/2+55,"
        f"drawtext=text='{line2}':fontcolor=white:fontsize=30:x=(w-text_w)/2:y=(h-text_h)/2+130"
    )
    if bg_type == "video" and bg_path:
        cmd = ["ffmpeg", "-y", "-stream_loop", "-1", "-ss", "1", "-t", "3", "-i", str(bg_path)]
    elif bg_type == "image" and bg_path:
        cmd = ["ffmpeg", "-y", "-loop", "1", "-i", str(bg_path), "-t", "3"]
    else:
        cmd = ["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c={bg_hex}:s=1080x1920:d=3"]
    if has_audio:
        cmd += ["-i", str(audio_path), "-t", "3", "-c:a", "aac", "-shortest"]
    else:
        cmd += ["-t", "3"]
    cmd += ["-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p", str(output_mp4)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        cmd[-3] = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fade=t=in:st=0:d=0.3"
        subprocess.run(cmd, capture_output=True, check=False)
    return output_mp4
