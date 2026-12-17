"""CTA Fetching: CTA text builder."""
from home.CTA import cta_builder


def fetch_cta_text(message: str = "Subscribe for daily trilingual Hadis") -> dict:
    return cta_builder.build_cta(message=message)


def run(*args, **kwargs):
    return fetch_cta_text(message=kwargs.get("message", "Subscribe for daily trilingual Hadis"))
