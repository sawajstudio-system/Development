import requests
from 04_ai_script.10_script_callback import generate_script_with_callback


def translate_shared(text: str, target_lang: str) -> str:
    if not text.strip():
        return ""
    ai_out = generate_script_with_callback(
        f"Translate accurately into {target_lang}. Return ONLY translation:\n{text}",
        fallback_text="",
    )
    if ai_out and ai_out.strip():
        return ai_out.strip()
    try:
        resp = requests.get(
            "https://api.mymemory.translated.net/get",
            params={"q": text[:450], "langpair": f"en|{target_lang}"},
            timeout=15,
        )
        if resp.status_code == 200:
            return resp.json().get("responseData", {}).get("translatedText", "").strip()
    except Exception:
        pass
    return text.strip()
