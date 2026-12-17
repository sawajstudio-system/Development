"""Hadis Short Fetching: Arabic text wrapper."""
from home.Hadis.Long_3m_to_10m.Fetching import Arabi as long_arabi


def run(*args, **kwargs):
    return long_arabi.run(*args, **kwargs)
