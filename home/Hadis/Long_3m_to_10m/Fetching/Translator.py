"""Hadis Long Fetching: Translator module."""

from Provider import text_fallback


def translate(text: str, target_lang: str) -> str:
    if not text.strip():
        raise ValueError("text is required for translate()")
    lang = target_lang.strip() if target_lang.strip() else "English"
    prompt = f"Translate the following hadis content into {lang}. Output only the translation:\n\n{text.strip()}"
    result = text_fallback.generate_with_fallback(prompt=prompt)
    return result["text"]


def run(*args, **kwargs):
    text = kwargs.get("text") or (args[0] if args else "")
    target_lang = kwargs.get("target_lang") or (args[1] if len(args) > 1 else "English")
    return translate(text, target_lang)
