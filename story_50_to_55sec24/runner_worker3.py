from config9.paths3 import track_used
from engine12.pipeline_worker9 import run_video_pipeline

def run(live_send: bool = True) -> dict:
    track_used("story_50_to_55sec24/runner_worker3.py")
    return run_video_pipeline(mode="story", target_sec=50, live_send=live_send)
