"""Intro Fetching: Intro title & subtitle builder."""
from home.Intro import intro_builder


def fetch_intro_text(title: str = "Sawajstudio Hadis", subtitle: str = "Arabic • Hindi • English") -> dict:
    return intro_builder.build_intro(title=title, subtitle=subtitle)


def run(*args, **kwargs):
    return fetch_intro_text(title=kwargs.get("title", "Sawajstudio Hadis"), subtitle=kwargs.get("subtitle", "Arabic • Hindi • English"))
