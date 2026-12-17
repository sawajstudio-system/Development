"""Hadis Story Render: Arabic wrapper."""
from home.Hadis.Long_3m_to_10m.Long_Render import Arabi as long_arabi


def run(*args, **kwargs):
    return long_arabi.run(*args, **kwargs)
