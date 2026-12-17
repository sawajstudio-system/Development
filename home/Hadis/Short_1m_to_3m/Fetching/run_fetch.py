"""Hadis Short Fetching: Combined fetch entrypoint."""
from home.Hadis.Short_1m_to_3m.Fetching import hadis_short_fetch, visual


def run(*args, **kwargs):
    return {
        "hadis": hadis_short_fetch.fetch_short_hadis(
            collection=kwargs.get("collection", "bukhari"),
            hadis_number=int(kwargs.get("hadis_number", 1)),
            max_chars=int(kwargs.get("max_chars", 450)),
        ),
        "videos": visual.run(query=kwargs.get("query", "peaceful islamic architecture"), per_page=kwargs.get("per_page", 5)),
    }
