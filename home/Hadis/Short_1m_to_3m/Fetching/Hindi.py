"""Hadis Short Fetching: Hindi text wrapper."""
from home.Hadis.Long_3m_to_10m.Fetching import Hindi as long_hindi


def run(*args, **kwargs):
    return long_hindi.run(*args, **kwargs)
