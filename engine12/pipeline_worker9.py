from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from engine12.ffmpeg_render_worker5 import concat_videos_safe, probe_duration

MODE_BOUNDS: dict[str, tuple[int, int, int]] = {
    "story": (50, 55, 52),
    "short": (60, 120, 75),
    "long": (180, 600, 240),
}


@dataclass(frozen=True)
class ModeSpec:
    mode: str
    min_sec: int
    max_sec: int
    target_sec: int
    orientation: str
    width: int
    height: int


def resolve_mode_spec(
    mode: str = "story",
    orientation: str | None = None,
    target_sec: int | None = None,
) -> ModeSpec:
    norm_mode = (mode or "story").strip().lower()
    if norm_mode not in MODE_BOUNDS:
        norm_mode = "story"
    min_s, max_s, default_target = MODE_BOUNDS[norm_mode]
    chosen_target = default_target if target_sec is None else max(min_s, min(max_s, int(target_sec)))

    if orientation:
        norm_orient = "landscape" if str(orientation).strip().lower() == "landscape" else "portrait"
    else:
        norm_orient = "landscape" if norm_mode == "long" else "portrait"

    if norm_orient == "landscape":
        width, height = 1920, 1080
    else:
        width, height = 1080, 1920

    return ModeSpec(
        mode=norm_mode,
        min_sec=min_s,
        max_sec=max_s,
        target_sec=chosen_target,
        orientation=norm_orient,
        width=width,
        height=height,
    )


def assemble_final_video(
    clips: list[str | Path],
    out_path: str | Path,
    mode: str = "story",
    orientation: str | None = None,
    target_sec: int | None = None,
    audio_mp3: str | Path | None = None,
    fps: int = 30,
) -> dict[str, Any]:
    spec = resolve_mode_spec(mode=mode, orientation=orientation, target_sec=target_sec)
    final_path = concat_videos_safe(
        clip_paths=clips,
        out_path=out_path,
        width=spec.width,
        height=spec.height,
        fps=fps,
        audio_mp3=audio_mp3,
    )
    return {
        "output": str(final_path),
        "mode": spec.mode,
        "orientation": spec.orientation,
        "target_sec": spec.target_sec,
        "duration_sec": probe_duration(final_path),
    }
