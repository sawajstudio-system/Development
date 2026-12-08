from config.paths import COLOR_DIR, track_used
def apply_fx_spec():
    track_used("cta_3_to_5sec/visual_fx_worker.py")
    return {"vignette": True, "lut_path": str(COLOR_DIR / "main_cinematic.cube")}
