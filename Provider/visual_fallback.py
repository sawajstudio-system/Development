from Provider import pexels, pixabay

def search_videos_fallback(query: str = "calm mosque night sky", per_page: int = 5) -> list[dict]:
    for fn in (pexels.search_videos, pixabay.search_videos):
        try:
            items = fn(query=query, per_page=per_page)
            if items:
                return items
        except Exception:
            continue
    return []

def run(*args, **kwargs):
    query = kwargs.get("query") or (args[0] if args else "calm mosque night sky")
    return search_videos_fallback(query=query, per_page=kwargs.get("per_page", 5))
