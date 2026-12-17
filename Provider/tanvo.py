"""Provider: Tanvo / narration text helper."""


def format_narration(text: str, max_chars: int = 400) -> str:
    cleaned = " ".join((text or "").split()).strip()
    return cleaned[: max(1, int(max_chars))].strip()


def run(*args, **kwargs):
    text = kwargs.get("text") or (args[0] if args else "")
    return format_narration(text=text, max_chars=kwargs.get("max_chars", 400))
