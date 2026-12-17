"""Hadis Long Fetching: Background video fetcher."""
from Provider import visual_fallback


def fetch_long_visual(query: str = "calm mosque night sky", per_page: int = 5) -> list[dict]:
    return visual_fallback.search_videos_fallback(query=query, per_page=per_page)


def run(*args, **kwargs):
    return fetch_long_visual(query=kwargs.get("query") or (args[0] if args else "calm mosque night sky"), per_page=kwargs.get("per_page", 5))
