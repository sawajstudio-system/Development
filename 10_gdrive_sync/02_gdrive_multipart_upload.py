import json
from pathlib import Path
import urllib.request
from 10_gdrive_sync.01_gdrive_token_refresh import refresh_gdrive_access_token


def upload_file_to_gdrive_folder(file_path: str, folder_id: str = "") -> dict:
    path = Path(file_path)
    if not path.exists():
        return {"uploaded": False, "error": "File missing"}
    token = refresh_gdrive_access_token()
    if not token:
        return {"uploaded": False, "error": "Missing GDrive credentials"}
    meta = {"name": path.name, **({"parents": [folder_id]} if folder_id else {})}
    boundary = "SawajBoundary778899"
    body = (
        f"--{boundary}\r\nContent-Type: application/json\r\n\r\n{json.dumps(meta)}"
        f"\r\n--{boundary}\r\nContent-Type: video/mp4\r\n\r\n".encode("utf-8")
        + path.read_bytes()
        + f"\r\n--{boundary}--\r\n".encode("utf-8")
    )
    req = urllib.request.Request(
        "https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&fields=id,name,webViewLink",
        data=body,
        headers={"Authorization": f"Bearer {token}", "Content-Type": f"multipart/related; boundary={boundary}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=240) as resp:
        parsed = json.loads(resp.read().decode("utf-8"))
    return {"uploaded": True, "file_id": parsed.get("id"), "link": parsed.get("webViewLink")}
