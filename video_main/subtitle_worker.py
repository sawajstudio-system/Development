import re
from config.paths import track_used

def split_two_words(text: str, size: int = 2) -> list[str]:
    track_used("video_main/subtitle_worker.py")
    clean = re.sub(r"[*_`#\"'“”‘’:/\\|<>~\[\]{}()।]+", " ", text or "")
    words = re.sub(r"\s+", " ", clean).strip().split()
    return [" ".join(words[i : i + size]) for i in range(0, len(words), size)]
