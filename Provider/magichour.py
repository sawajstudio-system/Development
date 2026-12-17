"""Provider: MagicHour visual fallback helper."""
from Provider import pexels, pixabay


def search_videos(query: str = "golden hour sky clouds", per_page: int = 5) -> list[dict]:
    for fn in (pexels.search_videos, pixabay.search_videos):
        try:
            items = fn(query=query, per_page=per_page)
            if items:
                return items
        except Exception:
            continue
    return []


def run(*args, **kwargs):
    query = kwargs.get("query") or (args[0] if args else "golden hour sky clouds")
    return search_videos(query=query, per_page=kwargs.get("per_page", 5))
