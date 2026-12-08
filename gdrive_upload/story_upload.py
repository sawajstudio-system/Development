    from config.paths import track_used
    from gdrive_upload.gdrive_retry_worker import upload_with_retry

    def upload_to_drive(p: str) -> dict:
        res = upload_with_retry(p, "story")
        if res.get("uploaded"):
            track_used("gdrive_upload/story_upload.py")
        return res
    