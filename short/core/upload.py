import json
import os
from pathlib import Path
import requests


def upload_short(file_path: Path) -> str:
    folder_id = (
        os.getenv("VIDEO_RENDER_GDRIVE_F_SHORT_VIDEOS_ID", "").strip()
        or os.getenv("VIDEO_RENDER_GDRIVE_F_STORY_VIDEOS_ID", "").strip()
        or os.getenv("VIDEO_RENDER_GDRIVE_F_INTRO_VIDEOS_ID", "").strip()
    )
    cid = os.getenv("GDRIVE_CLIENT_ID", "").strip()
    csec = os.getenv("GDRIVE_CLIENT_SECRET", "").strip()
    rtok = os.getenv("GDRIVE_REFRESH_TOKEN", "").strip()
    if not (folder_id and cid and csec and rtok):
        return "missing_gdrive_secrets"
    tok = requests.post(
        "https://oauth2.googleapis.com/token",
        data={"client_id": cid, "client_secret": csec, "refresh_token": rtok, "grant_type": "refresh_token"},
        timeout=30,
    )
    tok.raise_for_status()
    access = tok.json()["access_token"]
    meta = {"name": file_path.name, "parents": [folder_id]}
    res = requests.post(
        "https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&supportsAllDrives=true&fields=id",
        headers={"Authorization": f"Bearer {access}"},
        files={
            "metadata": ("metadata", json.dumps(meta), "application/json; charset=UTF-8"),
            "file": (file_path.name, file_path.read_bytes(), "video/mp4"),
        },
        timeout=240,
    )
    res.raise_for_status()
    return f"gdrive:{res.json().get('id')}"
