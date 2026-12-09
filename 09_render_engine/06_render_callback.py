from 01_shared_core.05_callback_runner import run_callback_chain
from 09_render_engine.05_ffmpeg_mp4_renderer import render_mp4_with_ffmpeg


def render_with_callback(bg_file: str | None, voice_file: str | None, out_path: str, cfg: dict, duration: float) -> bool:
    return bool(
        run_callback_chain(
            [
                lambda: render_mp4_with_ffmpeg(bg_file, voice_file, out_path, cfg["width"], cfg["height"], cfg["fps"], duration, cfg["crf"]),
                lambda: render_mp4_with_ffmpeg(None, voice_file, out_path, cfg["width"], cfg["height"], cfg["fps"], duration, cfg["crf"]),
            ],
            default=False,
        )
    )
