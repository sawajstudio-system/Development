"""Hadis Story Fetching: Story word timing builder."""
from home.Hadis.Long_3m_to_10m.Fetching import word_timing as long_timing


def run(*args, **kwargs):
    return long_timing.build_word_timings(
        text=kwargs.get("text") or (args[0] if args else ""),
        duration_sec=kwargs.get("duration_sec", 40.0),
        words_per_segment=kwargs.get("words_per_segment", 3),
    )
