"""Hadis Short Render: English wrapper."""
from home.Hadis.Long_3m_to_10m.Long_Render import English as long_english


def run(*args, **kwargs):
    return long_english.run(*args, **kwargs)
