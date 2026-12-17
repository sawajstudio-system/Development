"""Hadis Story Fetching: Translator wrapper."""
from home.Hadis.Long_3m_to_10m.Fetching import Translator as long_translator


def run(*args, **kwargs):
    return long_translator.run(*args, **kwargs)
