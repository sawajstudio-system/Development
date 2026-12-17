"""Outro Fetching: Outro closing text builder."""
from home.Outro import outro_builder


def fetch_outro_text(closing_text: str = "JazakAllah Khair for watching") -> dict:
    return outro_builder.build_outro(closing_text=closing_text)


def run(*args, **kwargs):
    return fetch_outro_text(closing_text=kwargs.get("closing_text", "JazakAllah Khair for watching"))
