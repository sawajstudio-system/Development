    from config.paths import track_used
    from story_50_to_55sec.config import MODE
    from engine.pipeline_worker import execute_pipeline
    from gdrive_upload.story_upload import upload_to_drive

    def run(live_send: bool = True) -> dict:
        track_used("story_50_to_55sec/runner_worker.py")
        res = execute_pipeline(mode=MODE, live_send=live_send)
        if res.get("status") == "ok" and res.get("output"):
            res["gdrive"] = upload_to_drive(res["output"])
        return res
    