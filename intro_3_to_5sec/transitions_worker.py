from config.paths import track_used
def fade_filter(dur=0.45):
    track_used("intro_3_to_5sec/transitions_worker.py")
    return f"fade=t=in:st=0:d={dur}"
