"""Hadis Long Fetching: English text fetcher."""

from home.Hadis.Long_3m_to_10m.Fetching import Translator


def fetch_english(source_text: str) -> str:
    return Translator.translate(source_text, "English")


def run(*args, **kwargs):
    source_text = kwargs.get("source_text") or (args[0] if args else "")
    return fetch_english(source_text)
