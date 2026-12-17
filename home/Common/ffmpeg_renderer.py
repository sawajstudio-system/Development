import os
import shutil
import subprocess
import urllib.request

def ensure_ffmpeg():
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg binary is not installed in PATH.")

def download_media(url, dest_path):
    os.makedirs(os.path.dirname(os.path.abspath(dest_path)), exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "SawajstudioBot/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp, open(dest_path, "wb") as out:
        out.write(resp.read())
    return dest_path

def pick_font(font_path=None, lang="hindi"):
    if font_path and os.path.isfile(font_path):
        return font_path
    candidates = {
        "hindi": ["Asset/Font_download/Hindi/NotoSansDevanagari-Variable.ttf", "Asset/Font_download/Hindi/Mukta-Bold.ttf"],
        "arabic": ["Asset/Font_download/Arabic/NotoNaskhArabic-Variable.ttf", "Asset/Font_download/Arabic/Amiri-Regular.ttf"],
        "english": ["Asset/Font_download/English/Inter-Variable.ttf", "Asset/Font_download/English/Montserrat-Variable.ttf"],
    }
    for path in candidates.get((lang or "hindi").lower(), []):
        if os.path.isfile(path):
            return path
    return None

def _escape_drawtext(text):
    cleaned = (text or "").replace("\\", "/").replace(":", "\\:").replace("'", "")
    return " ".join(cleaned.splitlines()).strip()

def render_mp4(bg_video_path, output_mp4, title_text="", body_text="", duration=15, width=1080, height=1920, audio_path=None, font_path=None, lang="hindi"):
    ensure_ffmpeg()
    os.makedirs(os.path.dirname(os.path.abspath(output_mp4)), exist_ok=True)
    safe_title = _escape_drawtext(title_text)[:120]
    safe_body = _escape_drawtext(body_text)[:300]
    chosen_font = pick_font(font_path=font_path, lang=lang)
    font_opt = f":fontfile='{chosen_font.replace(chr(92), chr(47))}'" if chosen_font else ""
    vf = f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},fps=30"
    if safe_title:
        vf += f",drawtext=text='{safe_title}'{font_opt}:x=(w-text_w)/2:y=h*0.18:fontsize=48:fontcolor=white:box=1:boxcolor=black@0.5:boxborderw=12"
    if safe_body:
        vf += f",drawtext=text='{safe_body}'{font_opt}:x=(w-text_w)/2:y=h*0.55:fontsize=36:fontcolor=white:box=1:boxcolor=black@0.5:boxborderw=12"
    cmd = ["ffmpeg", "-y", "-stream_loop", "-1", "-i", bg_video_path]
    if audio_path and os.path.isfile(audio_path):
        cmd += ["-i", audio_path, "-map", "0:v:0", "-map", "1:a:0", "-shortest"]
    else:
        cmd += ["-t", str(max(1, int(duration)))]
    cmd += ["-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "23", output_mp4]
    subprocess.run(cmd, check=True)
    return output_mp4

def run(*args, **kwargs):
    return render_mp4(bg_video_path=kwargs["bg_video_path"], output_mp4=kwargs["output_mp4"], title_text=kwargs.get("title_text", ""), body_text=kwargs.get("body_text", ""), duration=kwargs.get("duration", 15), width=kwargs.get("width", 1080), height=kwargs.get("height", 1920), audio_path=kwargs.get("audio_path"), font_path=kwargs.get("font_path"), lang=kwargs.get("lang", "hindi"))
