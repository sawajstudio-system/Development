"""CTA Fetching: CTA background visual selector."""
from Provider import visual_fallback


def fetch_cta_visual(query: str = "calm mosque night sky") -> dict:
    items = visual_fallback.search_videos_fallback(query=query, per_page=3)
    return items[0] if items else {}


def run(*args, **kwargs):
    return fetch_cta_visual(query=kwargs.get("query", "calm mosque night sky"))
