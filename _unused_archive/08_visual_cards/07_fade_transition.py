def build_fade_filter(duration_sec: float = 0.4) -> str:
    return f"fade=t=in:st=0:d={duration_sec}"
