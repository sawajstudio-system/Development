"""Hadis Long Fetching: Word timing segment builder."""
from home.Hadis.Long_3m_to_10m.Long_Render import word_swapper


def build_word_timings(text: str, duration_sec: float = 180.0, words_per_segment: int = 5) -> list[dict]:
    segs = word_swapper.build_segments(text, words_per_segment=words_per_segment)
    if not segs:
        return []
    step = max(0.5, float(duration_sec) / len(segs))
    return [
        {"index": i, "text": seg, "start": round(i * step, 2), "end": round((i + 1) * step, 2)}
        for i, seg in enumerate(segs)
    ]


def run(*args, **kwargs):
    text = kwargs.get("text") or (args[0] if args else "")
    return build_word_timings(text=text, duration_sec=kwargs.get("duration_sec", 180.0), words_per_segment=kwargs.get("words_per_segment", 5))
