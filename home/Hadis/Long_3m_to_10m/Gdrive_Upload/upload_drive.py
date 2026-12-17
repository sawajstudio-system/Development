import json, os, urllib.error, urllib.request

def upload_file(file_path: str, folder_id: str | None = None, access_token: str | None = None) -> dict:
    token = (access_token or os.getenv("GDRIVE_ACCESS_TOKEN") or "").strip()
    if not token:
        raise RuntimeError("GDRIVE_ACCESS_TOKEN is not set.")
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    target_folder = (folder_id or os.getenv("GDRIVE_FOLDER_ID") or "").strip()
    filename = os.path.basename(file_path)
    metadata = {"name": filename}
    if target_folder:
        metadata["parents"] = [target_folder]
    boundary = "SawajstudioDriveBoundary7MA4YWxkTrZu0gW"
    with open(file_path, "rb") as f:
        file_bytes = f.read()
    body = (f"--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{json.dumps(metadata)}\r\n--{boundary}\r\nContent-Type: application/octet-stream\r\n\r\n").encode("utf-8") + file_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")
    url = "https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart"
    req = urllib.request.Request(url, data=body, headers={"Authorization": f"Bearer {token}", "Content-Type": f"multipart/related; boundary={boundary}"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Google Drive upload failed ({exc.code}): {detail}") from exc

def run(*args, **kwargs):
    file_path = kwargs.get("file_path") or (args[0] if args else "")
    if not file_path:
        raise ValueError("file_path is required for upload_drive.run()")
    return upload_file(file_path=file_path, folder_id=kwargs.get("folder_id"), access_token=kwargs.get("access_token"))
