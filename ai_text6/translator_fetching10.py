from config9.paths3 import track_used
from ai_text6.gemini_fetching5 import call_gemini
from ai_text6.groq_fetching6 import call_groq

def translate_text(text: str, target_lang: str = "Hindi") -> str:
    track_used("ai_text6/translator_fetching10.py")
    prompt = f"Translate the following text accurately into {target_lang}. Return ONLY the translated text:\n{text}"
    for caller_fn in (call_gemini, call_groq):
        try:
            translated = caller_fn(prompt).strip()
            if translated:
                return translated
        except Exception:
            continue
    return text
