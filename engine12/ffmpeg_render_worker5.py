from __future__ import annotations

import logging
import shutil
import subprocess
from pathlib import Path
from typing import Iterable

logger = logging.getLogger(__name__)


def ensure_ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if not exe:
        raise RuntimeError("ffmpeg binary not found in PATH")
    return exe


def probe_duration(media_path: str | Path) -> float:
    ffprobe = shutil.which("ffprobe")
    p = Path(media_path)
    if not ffprobe or not p.is_file() or p.stat().st_size == 0:
        return 0.0
    cmd = [
        ffprobe,
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(p),
    ]
    try:
        out = subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL).strip()
        return max(0.0, float(out))
    except Exception:
        return 0.0


def build_solid_clip(
    out_path: str | Path,
    duration_sec: int = 6,
    width: int = 1080,
    height: int = 1920,
    fps: int = 30,
    color: str = "0x0f172a",
) -> Path:
    ffmpeg = ensure_ffmpeg()
    out_file = Path(out_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    dur = max(1, int(duration_sec))
    cmd = [
        ffmpeg,
        "-y",
        "-f",
        "lavfi",
        "-i",
        f"color=c={color}:s={width}x{height}:r={fps}:d={dur}",
        "-f",
        "lavfi",
        "-i",
        "anullsrc=r=44100:cl=stereo",
        "-t",
        str(dur),
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "23",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        "-ar",
        "44100",
        "-ac",
        "2",
        "-movflags",
        "+faststart",
        str(out_file),
    ]
    subprocess.run(cmd, check=True)
    return out_file


def concat_videos_safe(
    clip_paths: Iterable[str | Path],
    out_path: str | Path,
    width: int = 1080,
    height: int = 1920,
    fps: int = 30,
    audio_mp3: str | Path | None = None,
) -> Path:
    ffmpeg = ensure_ffmpeg()
    valid_clips = [Path(c) for c in clip_paths if c and Path(c).is_file() and Path(c).stat().st_size > 1024]
    if not valid_clips:
        raise RuntimeError("No valid video clips available for concatenation")

    out_file = Path(out_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)

    cmd: list[str] = [ffmpeg, "-y"]
    for clip in valid_clips:
        cmd.extend(["-i", str(clip)])

    has_external_audio = bool(audio_mp3 and Path(audio_mp3).is_file() and Path(audio_mp3).stat().st_size > 1024)
    if has_external_audio:
        cmd.extend(["-i", str(audio_mp3)])

    filter_parts: list[str] = []
    concat_inputs: list[str] = []
    for idx in range(len(valid_clips)):
        filter_parts.append(
            f"[{idx}:v]scale={width}:{height}:force_original_aspect_ratio=decrease,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:black,setsar=1,fps={fps},format=yuv420p[v{idx}]"
        )
        if not has_external_audio:
            filter_parts.append(f"anullsrc=r=44100:cl=stereo[a{idx}]")
            concat_inputs.append(f"[v{idx}][a{idx}]")
        else:
            concat_inputs.append(f"[v{idx}]")

    if has_external_audio:
        v_concat = "".join(concat_inputs) + f"concat=n={len(valid_clips)}:v=1:a=0[vout]"
        audio_idx = len(valid_clips)
        filter_parts.append(v_concat)
        filter_parts.append(f"[{audio_idx}:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo[aout]")
    else:
        filter_parts.append("".join(concat_inputs) + f"concat=n={len(valid_clips)}:v=1:a=1[vout][aout]")

    cmd.extend([
        "-filter_complex",
        ";".join(filter_parts),
        "-map",
        "[vout]",
        "-map",
        "[aout]",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "22",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        "-ar",
        "44100",
        "-ac",
        "2",
        "-movflags",
        "+faststart",
        str(out_file),
    ])

    logger.info("Running safe FFmpeg concat -> %s", out_file)
    subprocess.run(cmd, check=True)
    if not out_file.is_file() or out_file.stat().st_size < 1024:
        raise RuntimeError(f"Concat output failed or empty: {out_file}")
    return out_file
