import os
from config.paths import track_used

def get_folder_id(mode: str) -> str:
    track_used("gdrive_upload/gdrive_folder_worker.py")
    return {
        "long": os.getenv("GDRIVE_F_LONG_ID", ""),
        "short": os.getenv("GDRIVE_F_SHORT_ID", ""),
        "story": os.getenv("GDRIVE_F_STORY_ID", ""),
    }.get(mode, "")
