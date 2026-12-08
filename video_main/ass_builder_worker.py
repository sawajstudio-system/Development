from config.paths import track_used
def build_ass_header(w: int, h: int) -> str:
    track_used("video_main/ass_builder_worker.py")
    return f"[Script Info]\nTitle: Sawaj Studio\nPlayResX: {w}\nPlayResY: {h}\nScriptType: v4.00+\n"
