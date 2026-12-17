"""Hadis Long Render: Arabic text helper."""
from home.Hadis.Long_3m_to_10m.Fetching import Arabi as fetch_mod


def get_arabic_hadis(collection: str = "bukhari", hadis_number: int = 1) -> str:
    data = fetch_mod.fetch_arabi(collection=collection, hadis_number=hadis_number)
    return str(data.get("arabic") or data.get("text") or "").strip()


def run(*args, **kwargs):
    return get_arabic_hadis(collection=kwargs.get("collection", "bukhari"), hadis_number=kwargs.get("hadis_number", 1))
