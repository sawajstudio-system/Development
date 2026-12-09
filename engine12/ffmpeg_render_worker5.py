import subprocess
from pathlib import Path
from config9.paths3 import TEMP_DIR, track_used

def _img_to_clip(img_path: str, duration: float, out_mp4: str) -> None:
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loop",
            "1",
            "-i",
            img_path,
            "-f",
            "lavfi",
            "-i",
            "anullsrc=r=44100:cl=stereo",
            "-t",
            str(duration),
            "-vf",
            "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,format=yuv420p",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-r",
            "30",
            "-c:a",
            "aac",
            "-shortest",
            out_mp4,
        ],
        check=True,
    )

def render_complete_video(
    prefix: str,
    bg_media: dict,
    overlays: list,
    voice_mp3: str,
    duration: float,
    intro_png: str,
    outro_png: str,
    cta_png: str,
) -> str:
    track_used("engine12/ffmpeg_render_worker5.py")
    intro_mp4 = str(TEMP_DIR / f"{prefix}_intro.mp4")
    body_mp4 = str(TEMP_DIR / f"{prefix}_body.mp4")
    outro_mp4 = str(TEMP_DIR / f"{prefix}_outro.mp4")
    cta_mp4 = str(TEMP_DIR / f"{prefix}_cta.mp4")
    final_mp4 = str(TEMP_DIR / f"{prefix}_final_output.mp4")

    _img_to_clip(intro_png, 3.0, intro_mp4)
    _img_to_clip(outro_png, 3.0, outro_mp4)
    _img_to_clip(cta_png, 3.0, cta_mp4)

    bg_path = bg_media.get("path", "")
    if bg_media.get("type") == "video" and bg_path and Path(bg_path).exists():
        bg_input = ["-stream_loop", "-1", "-i", bg_path]
    elif bg_media.get("type") == "image" and bg_path and Path(bg_path).exists():
        bg_input = ["-loop", "1", "-i", bg_path]
    else:
        bg_input = ["-f", "lavfi", "-i", "color=c=#0B132B:s=1080x1920:r=30"]

    cmd = ["ffmpeg", "-y"] + bg_input
    for ov in overlays:
        cmd += ["-loop", "1", "-i", ov]
    cmd += ["-i", voice_mp3]

    audio_idx = len(overlays) + 1
    seg_dur = duration / max(len(overlays), 1)

    filters = [
        "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,eq=brightness=-0.06[v0]"
    ]
    prev = "v0"
    for idx in range(len(overlays)):
        t0 = round(idx * seg_dur, 2)
        t1 = round((idx + 1) * seg_dur, 2)
        nxt = f"v{idx + 1}"
        filters.append(f"[{prev}][{idx + 1}:v]overlay=0:0:enable='between(t,{t0},{t1})'[{nxt}]")
        prev = nxt
    filters.append(f"[{prev}]format=yuv420p[vout]")

    cmd += [
        "-filter_complex",
        ";".join(filters),
        "-map",
        "[vout]",
        "-map",
        f"{audio_idx}:a",
        "-t",
        str(duration),
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-r",
        "30",
        "-c:a",
        "aac",
        "-ar",
        "44100",
        "-ac",
        "2",
        body_mp4,
    ]
    subprocess.run(cmd, check=True)

    concat_list = TEMP_DIR / f"{prefix}_concat.txt"
    concat_list.write_text(
        f"file '{intro_mp4}'\nfile '{body_mp4}'\nfile '{outro_mp4}'\nfile '{cta_mp4}'\n",
        encoding="utf-8",
    )
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", final_mp4],
        check=True,
    )
    return final_mp4
