from 04_ai_script.11_shared_translator import translate_shared


def to_hindi(text: str) -> str:
    return translate_shared(text, "hi") or "इस्लामी मार्गदर्शन और हदीस शरीफ़"
