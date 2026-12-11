from config9.paths3 import track_used

def get_fade_filter(duration: float = 3.0, fade_in: float = 0.5, fade_out: float = 0.5) -> str:
    track_used("video_main26/transitions_worker8.py")
    d = max(1.0, float(duration))
    out_start = max(0.1, d - float(fade_out))
    return f"fade=t=in:st=0:d={fade_in},fade=t=out:st={out_start}:d={fade_out}"
