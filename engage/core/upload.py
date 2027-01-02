import json
import os
from pathlib import Path
import requests

def upload_part(file_path: Path) -> str:
    folder_id = (os.getenv("VIDEO_RENDER_GDRIVE_F_ENGAGE_VIDEOS_ID", "").strip() or os.getenv("VIDEO_RENDER_GDRIVE_F_CTA_VIDEOS_ID", "").strip() or os.getenv("VIDEO_RENDER_GDRIVE_F_INTRO_VIDEOS_ID", "").strip())
    cid = os.getenv("GDRIVE_CLIENT_ID", "").strip()
    csec = os.getenv("GDRIVE_CLIENT_SECRET", "").strip()
    rtok = os.getenv("GDRIVE_REFRESH_TOKEN", "").strip()
    if not (folder_id and cid and csec and rtok):
        return "missing_gdrive_secrets"
    access = requests.post(
        "https://oauth2.googleapis.com/token",
        data={"client_id": cid, "client_secret": csec, "refresh_token": rtok, "grant_type": "refresh_token"},
        timeout=30,
    ).json()["access_token"]
    meta = {"name": file_path.name, "parents": [folder_id]}
    res = requests.post(
        "https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&supportsAllDrives=true&fields=id",
        headers={"Authorization": f"Bearer {access}"},
        files={
            "metadata": ("metadata", json.dumps(meta), "application/json; charset=UTF-8"),
            "file": (file_path.name, file_path.read_bytes(), "video/mp4"),
        },
        timeout=180,
    )
    res.raise_for_status()
    return f"gdrive:{res.json().get('id')}"

upload_engage = upload_part
