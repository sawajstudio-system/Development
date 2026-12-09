import os
from config9.paths3 import track_used

def upload_to_gdrive(file_path: str, mode: str) -> str:
    track_used("gdrive_upload15/gdrive_upload_worker5.py")
    client_id = os.getenv("GDRIVE_CLIENT_ID", "").strip()
    client_secret = os.getenv("GDRIVE_CLIENT_SECRET", "").strip()
    refresh_token = os.getenv("GDRIVE_REFRESH_TOKEN", "").strip()
    folder_map = {
        "story": os.getenv("GDRIVE_F_STORY_ID", ""),
        "short": os.getenv("GDRIVE_F_SHORT_ID", ""),
        "long": os.getenv("GDRIVE_F_LONG_ID", ""),
    }
    folder_id = folder_map.get(mode, "").strip()
    if not (client_id and client_secret and refresh_token and folder_id):
        return ""
    try:
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaFileUpload

        creds = Credentials(
            None,
            refresh_token=refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=client_id,
            client_secret=client_secret,
        )
        service = build("drive", "v3", credentials=creds)
        meta = {"name": os.path.basename(file_path), "parents": [folder_id]}
        media = MediaFileUpload(file_path, mimetype="video/mp4", resumable=True)
        created = service.files().create(body=meta, media_body=media, fields="id").execute()
        return created.get("id", "")
    except Exception:
        return ""
