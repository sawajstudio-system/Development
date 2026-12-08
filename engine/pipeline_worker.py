from config.paths import track_used
from config.settings import MODE_SPECS
from engine.composer_worker import build_bilingual_video

def execute_pipeline(mode: str, live_send: bool = True) -> dict:
    track_used("engine/pipeline_worker.py")
    cfg = MODE_SPECS.get(mode, MODE_SPECS["story"])
    return build_bilingual_video(mode=mode, cfg=cfg, live_send=live_send)
