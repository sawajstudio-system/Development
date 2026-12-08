import json, urllib.request
from pathlib import Path
from config.paths import track_used
from gdrive_upload.gdrive_auth_worker import get_access_token
from gdrive_upload.gdrive_folder_worker import get_folder_id

def upload_file(file_path: str, mode: str) -> dict:
    p = Path(file_path)
    if not p.exists():
        return {"uploaded": False, "error": "File not found"}
    token = get_access_token()
    if not token:
        return {"uploaded": False, "error": "Missing GDrive credentials"}
    fid = get_folder_id(mode)
    try:
        meta = {"name": p.name, **({"parents": [fid]} if fid else {})}
        boundary = "SawajBoundary778899"
        body = (
            f"--{boundary}\r\nContent-Type: application/json\r\n\r\n{json.dumps(meta)}\r\n"
            f"--{boundary}\r\nContent-Type: video/mp4\r\n\r\n".encode()
            + p.read_bytes()
            + f"\r\n--{boundary}--\r\n".encode()
        )
        up_req = urllib.request.Request(
            "https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&fields=id,name,webViewLink",
            data=body,
            headers={"Authorization": f"Bearer {token}", "Content-Type": f"multipart/related; boundary={boundary}"},
            method="POST",
        )
        res = json.loads(urllib.request.urlopen(up_req, timeout=240).read().decode())
        track_used("gdrive_upload/gdrive_upload_worker.py")
        return {"uploaded": True, "file_id": res.get("id"), "link": res.get("webViewLink")}
    except Exception as e:
        return {"uploaded": False, "error": str(e)}
