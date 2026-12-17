"""Hadis Long Render: English text helper."""
from home.Hadis.Long_3m_to_10m.Fetching import English as fetch_mod


def get_english_hadis(source_text: str) -> str:
    return fetch_mod.fetch_english(source_text)


def run(*args, **kwargs):
    return get_english_hadis(source_text=kwargs.get("source_text") or (args[0] if args else ""))
