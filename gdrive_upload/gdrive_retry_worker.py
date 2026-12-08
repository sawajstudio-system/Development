from config.paths import track_used
from gdrive_upload.gdrive_upload_worker import upload_file

def upload_with_retry(file_path: str, mode: str, retries: int = 2) -> dict:
    last = {"uploaded": False}
    for _ in range(retries + 1):
        last = upload_file(file_path, mode)
        if last.get("uploaded"):
            track_used("gdrive_upload/gdrive_retry_worker.py")
            return last
    return last
