    from config.paths import track_used
    from long_3_to_10min.config import MODE
    from engine.pipeline_worker import execute_pipeline
    from gdrive_upload.long_upload import upload_to_drive

    def run(live_send: bool = True) -> dict:
        track_used("long_3_to_10min/runner_worker.py")
        res = execute_pipeline(mode=MODE, live_send=live_send)
        if res.get("status") == "ok" and res.get("output"):
            res["gdrive"] = upload_to_drive(res["output"])
        return res
    