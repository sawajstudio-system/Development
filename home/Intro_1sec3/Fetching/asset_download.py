"""Intro Fetching: Media downloader wrapper."""
from home.Common import ffmpeg_renderer


def download_intro_asset(url: str, dest_path: str = "tmp/intro_bg.mp4") -> str:
    return ffmpeg_renderer.download_media(url, dest_path)


def run(*args, **kwargs):
    return download_intro_asset(url=kwargs["url"], dest_path=kwargs.get("dest_path", "tmp/intro_bg.mp4"))
