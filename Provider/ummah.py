import json, os, urllib.parse, urllib.request

def fetch_hadis(collection: str = "bukhari", hadis_number: int = 1) -> dict:
    col = urllib.parse.quote((collection or "bukhari").strip().lower())
    num = max(1, int(hadis_number))
    api_key = (os.getenv("UMMAH_API_KEY") or "").strip()
    url = f"https://api.sunnah.com/v1/collections/{col}/hadiths/{num}"
    headers = {"Accept": "application/json", "User-Agent": "SawajstudioBot/1.0"}
    if api_key:
        headers["x-api-key"] = api_key
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    hadiths = payload.get("hadiths") or ([payload] if isinstance(payload, dict) else [])
    first = hadiths[0] if hadiths else payload
    arabic = ""
    english = ""
    if isinstance(first, dict):
        for body in (first.get("hadith") or []):
            if isinstance(body, dict):
                lang = str(body.get("lang") or "").lower()
                txt = str(body.get("body") or "").strip()
                if lang == "ar" and not arabic:
                    arabic = txt
                elif lang in ("en", "eng") and not english:
                    english = txt
        arabic = arabic or str(first.get("arabic") or first.get("text") or "").strip()
        english = english or str(first.get("english") or "").strip()
    return {"collection": collection, "hadis_number": num, "arabic": arabic, "text": arabic or english, "english": english}

def run(*args, **kwargs):
    return fetch_hadis(collection=kwargs.get("collection", "bukhari"), hadis_number=kwargs.get("hadis_number", 1))
