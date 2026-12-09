from config9.paths3 import track_used
from engine12.pipeline_worker9 import run_video_pipeline

def run(live_send: bool = True) -> dict:
    track_used("long_3_to_10min20/runner_worker3.py")
    return run_video_pipeline(mode="long", target_sec=240, live_send=live_send)
