"""Common FFmpeg renderer with Asset font selection and concat helper."""
import os
import shutil
import subprocess
import tempfile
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
        "hindi": [
            "Asset/Font_download/Hindi/NotoSansDevanagari-Variable.ttf",
            "Asset/Font_download/Hindi/Mukta-Bold.ttf",
        ],
        "arabic": [
            "Asset/Font_download/Arabic/NotoNaskhArabic-Variable.ttf",
            "Asset/Font_download/Arabic/Amiri-Regular.ttf",
        ],
        "english": [
            "Asset/Font_download/English/Inter-Variable.ttf",
            "Asset/Font_download/English/Montserrat-Variable.ttf",
        ],
    }
    for path in candidates.get((lang or "hindi").lower(), []):
        if os.path.isfile(path):
            return path
    return None


def _escape_drawtext(text):
    cleaned = (text or "").replace("\", "/").replace(":", "\:").replace("'", "").replace('"', "")
    return " ".join(cleaned.splitlines()).strip()


def render_mp4(
    bg_video_path,
    output_mp4,
    title_text="",
    body_text="",
    duration=15,
    width=1080,
    height=1920,
    audio_path=None,
    font_path=None,
    lang="hindi",
):
    ensure_ffmpeg()
    os.makedirs(os.path.dirname(os.path.abspath(output_mp4)), exist_ok=True)
    safe_title = _escape_drawtext(title_text)[:120]
    safe_body = _escape_drawtext(body_text)[:300]
    chosen_font = pick_font(font_path=font_path, lang=lang)
    fp = chosen_font.replace("\", "/") if chosen_font else ""
    font_opt = f":fontfile={fp}" if fp else ""
    vf = f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},fps=30"
    if safe_title:
        vf += f",drawtext=text={safe_title}{font_opt}:x=(w-text_w)/2:y=h*0.18:fontsize=48:fontcolor=white:box=1:boxcolor=black@0.5:boxborderw=12"
    if safe_body:
        vf += f",drawtext=text={safe_body}{font_opt}:x=(w-text_w)/2:y=h*0.55:fontsize=36:fontcolor=white:box=1:boxcolor=black@0.5:boxborderw=12"
    cmd = ["ffmpeg", "-y", "-stream_loop", "-1", "-i", bg_video_path]
    if audio_path and os.path.isfile(audio_path):
        cmd += ["-i", audio_path, "-map", "0:v:0", "-map", "1:a:0", "-shortest"]
    else:
        cmd += ["-t", str(max(1, int(duration)))]
    cmd += ["-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "23", output_mp4]
    subprocess.run(cmd, check=True)
    return output_mp4


def concat_videos(video_paths, output_mp4):
    ensure_ffmpeg()
    valid_paths = [p for p in (video_paths or []) if p and os.path.isfile(p)]
    if not valid_paths:
        raise ValueError("No valid video files provided to concat_videos().")
    os.makedirs(os.path.dirname(os.path.abspath(output_mp4)), exist_ok=True)
    if len(valid_paths) == 1:
        shutil.copyfile(valid_paths[0], output_mp4)
        return output_mp4
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as tf:
        for vp in valid_paths:
            abs_vp = os.path.abspath(vp).replace("\", "/").replace("'", "")
            tf.write(f"file {abs_vp}\n")
        list_file = tf.name
    try:
        cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_file, "-c", "copy", output_mp4]
        subprocess.run(cmd, check=True)
    finally:
        if os.path.exists(list_file):
            os.remove(list_file)
    return output_mp4


def run(*args, **kwargs):
    if kwargs.get("video_paths") is not None or kwargs.get("mode") == "concat":
        return concat_videos(
            video_paths=kwargs.get("video_paths") or (args[0] if args else []),
            output_mp4=kwargs["output_mp4"],
        )
    return render_mp4(
        bg_video_path=kwargs["bg_video_path"],
        output_mp4=kwargs["output_mp4"],
        title_text=kwargs.get("title_text", ""),
        body_text=kwargs.get("body_text", ""),
        duration=kwargs.get("duration", 15),
        width=kwargs.get("width", 1080),
        height=kwargs.get("height", 1920),
        audio_path=kwargs.get("audio_path"),
        font_path=kwargs.get("font_path"),
        lang=kwargs.get("lang", "hindi"),
    )
