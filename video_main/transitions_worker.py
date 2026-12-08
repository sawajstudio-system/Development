from config.paths import track_used
def fade_filter(dur=0.30):
    track_used("video_main/transitions_worker.py")
    return f"fade=t=in:st=0:d={dur}"
