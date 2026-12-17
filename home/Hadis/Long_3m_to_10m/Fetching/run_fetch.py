"""Hadis Long Fetching: Combined fetch entrypoint."""
from home.Hadis.Long_3m_to_10m.Fetching import hadis_text, visual


def run(*args, **kwargs):
    col = kwargs.get("collection", "bukhari")
    num = int(kwargs.get("hadis_number", 1))
    query = kwargs.get("query", "calm mosque night sky")
    return {
        "hadis": hadis_text.build_trilingual_hadis(collection=col, hadis_number=num),
        "videos": visual.fetch_long_visual(query=query, per_page=kwargs.get("per_page", 5)),
    }
