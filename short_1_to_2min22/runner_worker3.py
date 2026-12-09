from config9.paths3 import track_used
from engine12.pipeline_worker9 import run_video_pipeline

def run(live_send: bool = True) -> dict:
    track_used("short_1_to_2min22/runner_worker3.py")
    return run_video_pipeline(mode="short", target_sec=90, live_send=live_send)
