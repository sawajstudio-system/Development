"""Hadis Story Fetching: Combined fetch entrypoint."""
from home.Hadis.Story_30s_to_55s.Fetching import hadis_story_fetch, visual


def run(*args, **kwargs):
    return {
        "hadis": hadis_story_fetch.fetch_story_hadis(
            collection=kwargs.get("collection", "bukhari"),
            hadis_number=int(kwargs.get("hadis_number", 1)),
            max_chars=int(kwargs.get("max_chars", 240)),
        ),
        "videos": visual.run(query=kwargs.get("query", "golden hour sky clouds"), per_page=kwargs.get("per_page", 5)),
    }
