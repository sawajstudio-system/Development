import requests
from config.paths import track_used
from ai_text.base import clean_ai_response
from ai_text.gemini_fetching import fetch_ai as gemini_ai
from ai_text.groq_fetching import fetch_ai as groq_ai
from ai_text.openrouter_fetching import fetch_ai as openrouter_ai
from ai_text.cloudflare_fetching import fetch_ai as cloudflare_ai
from ai_text.nvidia_fetching import fetch_ai as nvidia_ai
from ai_text.cohere_fetching import fetch_ai as cohere_ai
from ai_text.huggingface_fetching import fetch_ai as hf_ai

def generate_ai_text(prompt: str, max_tokens: int = 500):
    for fn in (gemini_ai, groq_ai, openrouter_ai, cloudflare_ai, nvidia_ai, cohere_ai, hf_ai):
        res = fn(prompt, max_tokens)
        if res:
            track_used("ai_text/translator_fetching.py")
            return clean_ai_response(res)
    return None

def translate_text(text: str, target_lang: str = "ar") -> str:
    clean_src = (text or "").strip()
    if not clean_src:
        return ""
    res = generate_ai_text(f"Translate this accurately into {target_lang}. Output ONLY the translation:\n\n{clean_src}", 500)
    if res:
        return res.strip()
    try:
        r = requests.get(
            "https://api.mymemory.translated.net/get",
            params={"q": clean_src[:450], "langpair": f"en|{target_lang}"},
            timeout=15,
        )
        if r.status_code == 200:
            track_used("ai_text/translator_fetching.py")
            return r.json().get("responseData", {}).get("translatedText", "").strip()
    except Exception:
        pass
    return ""
