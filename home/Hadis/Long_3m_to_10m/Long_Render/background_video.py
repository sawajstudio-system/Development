"""Hadis Long Render: Background video selector using Pexels/Pixabay providers."""

from Provider import pexels, pixabay


def pick_background_video(query: str = "calm mosque night sky", per_page: int = 5) -> dict:
    for fn in (pexels.search_videos, pixabay.search_videos):
        try:
            items = fn(query=query, per_page=per_page)
            if items:
                return items[0]
        except Exception:
            continue
    raise RuntimeError(f"No background video found for query: {query}")


def run(*args, **kwargs):
    query = kwargs.get("query") or (args[0] if args else "calm mosque night sky")
    return pick_background_video(query=query, per_page=kwargs.get("per_page", 5))
