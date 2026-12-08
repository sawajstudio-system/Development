from config.paths import COLOR_DIR, track_used
def apply_fx_spec():
    track_used("intro_3_to_5sec/visual_fx_worker.py")
    track_used("color/intro_cinematic.cube")
    return {"vignette": True, "lut_path": str(COLOR_DIR / "intro_cinematic.cube")}
