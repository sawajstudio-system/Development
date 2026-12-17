"""Provider: Pollinations image URL builder."""
import urllib.parse


def build_image_url(prompt: str, width: int = 1080, height: int = 1920) -> str:
    q = urllib.parse.quote((prompt or "peaceful islamic sky").strip())
    return f"https://image.pollinations.ai/prompt/{q}?width={int(width)}&height={int(height)}&nologo=true"


def run(*args, **kwargs):
    prompt = kwargs.get("prompt") or (args[0] if args else "peaceful islamic sky")
    return build_image_url(prompt=prompt, width=kwargs.get("width", 1080), height=kwargs.get("height", 1920))
