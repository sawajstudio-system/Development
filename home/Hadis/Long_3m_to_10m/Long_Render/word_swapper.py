"""Hadis Long Render: Word swapper & timing segment helper."""


def swap_words(text: str, replacements: dict[str, str] | None = None) -> str:
    result = text or ""
    for old, new in (replacements or {}).items():
        result = result.replace(old, new)
    return result


def build_segments(text: str, words_per_segment: int = 5) -> list[str]:
    words = [w for w in (text or "").split() if w.strip()]
    if not words:
        return []
    step = max(1, int(words_per_segment))
    return [" ".join(words[i : i + step]) for i in range(0, len(words), step)]


def run(*args, **kwargs):
    text = kwargs.get("text") or (args[0] if args else "")
    if "segments" in kwargs or kwargs.get("mode") == "segments":
        return build_segments(text, kwargs.get("words_per_segment", 5))
    return swap_words(text, kwargs.get("replacements"))
