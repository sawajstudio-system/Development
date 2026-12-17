"""Intro Fetching: Intro background visual selector."""
from Provider import visual_fallback


def fetch_intro_visual(query: str = "golden hour sky clouds") -> dict:
    items = visual_fallback.search_videos_fallback(query=query, per_page=3)
    return items[0] if items else {}


def run(*args, **kwargs):
    return fetch_intro_visual(query=kwargs.get("query", "golden hour sky clouds"))
