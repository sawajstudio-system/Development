"""Hadis Long Fetching: Arabi text fetcher."""

from Provider import ummah


def fetch_arabi(collection: str = "bukhari", hadis_number: int = 1) -> dict:
    return ummah.fetch_hadis(collection=collection, hadis_number=hadis_number)


def run(*args, **kwargs):
    collection = kwargs.get("collection", "bukhari")
    hadis_number = kwargs.get("hadis_number", 1)
    return fetch_arabi(collection, hadis_number)
