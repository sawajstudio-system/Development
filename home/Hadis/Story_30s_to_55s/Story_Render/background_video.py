"""Hadis Story Render: Background video selector."""
from home.Hadis.Long_3m_to_10m.Long_Render import background_video as long_bg


def run(*args, **kwargs):
    return long_bg.run(query=kwargs.get("query") or (args[0] if args else "golden hour sky clouds"), per_page=kwargs.get("per_page", 5))
