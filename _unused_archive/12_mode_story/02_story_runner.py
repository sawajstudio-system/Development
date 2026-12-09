from pathlib import Path
from 09_render_engine.07_video_composer import compose_mode_video
from 10_gdrive_sync.03_story_drive_uploader import upload_story_video


def run_story(temp_dir: Path = Path("09_render_engine/temp")) -> dict:
    result = compose_mode_video("story", temp_dir)
    if result.get("status") == "ok" and result.get("output"):
        result["gdrive"] = upload_story_video(result["output"])
    return result
