"""Hadis Short Fetching: English text wrapper."""
from home.Hadis.Long_3m_to_10m.Fetching import English as long_english


def run(*args, **kwargs):
    return long_english.run(*args, **kwargs)
