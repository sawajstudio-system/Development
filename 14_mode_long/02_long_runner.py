from pathlib import Path
from 09_render_engine.07_video_composer import compose_mode_video
from 10_gdrive_sync.05_long_drive_uploader import upload_long_video


def run_long(temp_dir: Path = Path("09_render_engine/temp")) -> dict:
    result = compose_mode_video("long", temp_dir)
    if result.get("status") == "ok" and result.get("output"):
        result["gdrive"] = upload_long_video(result["output"])
    return result
