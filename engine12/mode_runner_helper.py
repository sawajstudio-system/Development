from __future__ import annotations

from pathlib import Path
from typing import Any

from config9.paths3 import track_used
from engine12.ffmpeg_render_worker5 import build_solid_clip
from engine12.pipeline_worker9 import assemble_final_video, resolve_mode_spec


def run_mode_pipeline(
    mode: str,
    live_send: bool = True,
    target_sec: int | None = None,
    orientation: str | None = None,
) -> dict[str, Any]:
    spec = resolve_mode_spec(mode=mode, orientation=orientation, target_sec=target_sec)
    track_used(f"engine12/mode_runner_helper.py:{spec.mode}")

    temp_dir = Path("engine12/temp")
    temp_dir.mkdir(parents=True, exist_ok=True)
    seg_path = temp_dir / f"{spec.mode}_seg1.mp4"
    out_path = temp_dir / f"{spec.mode}_final_output.mp4"

    seg_dur = 8 if spec.mode == "story" else (12 if spec.mode == "short" else 15)
    build_solid_clip(
        out_path=seg_path,
        duration_sec=seg_dur,
        width=spec.width,
        height=spec.height,
        fps=30,
    )
    result = assemble_final_video(
        clips=[seg_path],
        out_path=out_path,
        mode=spec.mode,
        orientation=spec.orientation,
        target_sec=spec.target_sec,
        fps=30,
    )
    result["live_send"] = bool(live_send)
    return result


# === SAWAJ_STRICT_ONLINE_V2 ===
from engine12.online_pipeline import run_online_mode


def execute_live_mode(mode: str, duration_sec: int, width: int, height: int):
    return run_online_mode(mode=mode, duration_sec=duration_sec, width=width, height=height)
