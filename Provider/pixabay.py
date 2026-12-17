import json, os, urllib.parse, urllib.request

def search_videos(query: str = "calm mosque night sky", per_page: int = 5) -> list[dict]:
    key = (os.getenv("PIXABAY_API_KEY") or "").strip()
    if not key:
        raise RuntimeError("PIXABAY_API_KEY not set")
    q = urllib.parse.quote((query or "calm mosque night sky").strip())
    url = f"https://pixabay.com/api/videos/?key={key}&q={q}&per_page={max(1, int(per_page))}"
    req = urllib.request.Request(url, headers={"User-Agent": "SawajstudioBot/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    results = []
    for hit in data.get("hits") or []:
        videos = hit.get("videos") or {}
        chosen = videos.get("large") or videos.get("medium") or videos.get("small") or {}
        if chosen.get("url"):
            results.append({"provider": "pixabay", "id": hit.get("id"), "url": chosen.get("url"), "width": chosen.get("width"), "height": chosen.get("height")})
    return results

def run(*args, **kwargs):
    query = kwargs.get("query") or (args[0] if args else "calm mosque night sky")
    return search_videos(query=query, per_page=kwargs.get("per_page", 5))
