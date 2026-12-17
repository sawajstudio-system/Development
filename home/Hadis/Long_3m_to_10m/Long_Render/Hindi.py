"""Hadis Long Render: Hindi text helper."""
from home.Hadis.Long_3m_to_10m.Fetching import Hindi as fetch_mod


def get_hindi_hadis(source_text: str) -> str:
    return fetch_mod.fetch_hindi(source_text)


def run(*args, **kwargs):
    return get_hindi_hadis(source_text=kwargs.get("source_text") or (args[0] if args else ""))
