from config.paths import COLOR_DIR, track_used
def apply_fx_spec():
    track_used("video_main/visual_fx_worker.py")
    track_used("color/main_cinematic.cube")
    return {"vignette": True, "lut_path": str(COLOR_DIR / "main_cinematic.cube")}
