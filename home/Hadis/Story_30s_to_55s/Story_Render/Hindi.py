"""Hadis Story Render: Hindi wrapper."""
from home.Hadis.Long_3m_to_10m.Long_Render import Hindi as long_hindi


def run(*args, **kwargs):
    return long_hindi.run(*args, **kwargs)
