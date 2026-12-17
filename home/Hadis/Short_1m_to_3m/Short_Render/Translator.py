"""Hadis Short Render: Translator wrapper."""
from home.Hadis.Long_3m_to_10m.Long_Render import Translator as long_translator


def run(*args, **kwargs):
    return long_translator.run(*args, **kwargs)
