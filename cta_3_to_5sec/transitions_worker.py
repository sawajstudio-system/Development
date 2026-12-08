from config.paths import track_used
def fade_filter(dur=0.35):
    track_used("cta_3_to_5sec/transitions_worker.py")
    return f"fade=t=in:st=0:d={dur}"
