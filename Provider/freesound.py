"""Provider: Freesound audio search helper."""
import json
import os
import urllib.parse
import urllib.request


def search_sounds(query: str = "soft ambient wind", per_page: int = 5) -> list[dict]:
    key = (os.getenv("FREESOUND_API_KEY") or "").strip()
    if not key:
        return []
    q = urllib.parse.quote((query or "soft ambient wind").strip())
    url = f"https://freesound.org/apiv2/search/text/?query={q}&page_size={max(1, int(per_page))}&token={key}"
    req = urllib.request.Request(url, headers={"User-Agent": "SawajstudioBot/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return [
        {"provider": "freesound", "id": hit.get("id"), "name": hit.get("name")}
        for hit in (data.get("results") or [])
    ]


def run(*args, **kwargs):
    query = kwargs.get("query") or (args[0] if args else "soft ambient wind")
    return search_sounds(query=query, per_page=kwargs.get("per_page", 5))
