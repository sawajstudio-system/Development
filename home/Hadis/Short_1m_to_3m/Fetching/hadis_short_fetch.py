from home.Hadis.Long_3m_to_10m.Fetching import hadis_text

def fetch_short_hadis(collection="bukhari", hadis_number=1, max_chars=450):
    data = hadis_text.build_trilingual_hadis(collection=collection, hadis_number=hadis_number)
    limit = max(80, int(max_chars))
    return {"collection": data["collection"], "hadis_number": data["hadis_number"], "arabic": (data.get("arabic") or "")[:limit].strip(), "english": (data.get("english") or "")[:limit].strip(), "hindi": (data.get("hindi") or "")[:limit].strip()}

def run(*args, **kwargs):
    return fetch_short_hadis(collection=kwargs.get("collection", "bukhari"), hadis_number=kwargs.get("hadis_number", 1), max_chars=kwargs.get("max_chars", 450))
