from home.Hadis.Short_1m_to_3m.Fetching import hadis_short_fetch

def fetch_story_hadis(collection="bukhari", hadis_number=1, max_chars=240):
    return hadis_short_fetch.fetch_short_hadis(collection=collection, hadis_number=hadis_number, max_chars=max_chars)

def run(*args, **kwargs):
    return fetch_story_hadis(collection=kwargs.get("collection", "bukhari"), hadis_number=kwargs.get("hadis_number", 1), max_chars=kwargs.get("max_chars", 240))
