import json, os, urllib.parse, urllib.request

def search_videos(query: str = "calm mosque night sky", per_page: int = 5) -> list[dict]:
    key = (os.getenv("PEXELS_API_KEY") or "").strip()
    if not key:
        raise RuntimeError("PEXELS_API_KEY not set")
    q = urllib.parse.quote((query or "calm mosque night sky").strip())
    url = f"https://api.pexels.com/videos/search?query={q}&per_page={max(1, int(per_page))}"
    req = urllib.request.Request(url, headers={"Authorization": key, "User-Agent": "SawajstudioBot/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    results = []
    for vid in data.get("videos") or []:
        files = vid.get("video_files") or []
        best = next((f for f in files if f.get("link")), None)
        if best:
            results.append({"provider": "pexels", "id": vid.get("id"), "url": best.get("link"), "width": best.get("width"), "height": best.get("height")})
    return results

def run(*args, **kwargs):
    query = kwargs.get("query") or (args[0] if args else "calm mosque night sky")
    return search_videos(query=query, per_page=kwargs.get("per_page", 5))
