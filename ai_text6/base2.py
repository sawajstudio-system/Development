import json
import re
from config9.paths3 import track_used
from ai_text6.gemini_fetching5 import call_gemini
from ai_text6.groq_fetching6 import call_groq
from ai_text6.openrouter_fetching9 import call_openrouter
from ai_text6.nvidia_fetching8 import call_nvidia

def _extract_json(raw_text: str) -> dict:
    if not raw_text: return {}
    match = re.search(r"\{[\s\S]*\}", raw_text)
    if not match: return {}
    try: return json.loads(match.group(0))
    except Exception: return {}

def generate_script_bundle(hadith_data: dict, mode: str = "story") -> dict:
    track_used("ai_text6/base2.py")
    ar_src = hadith_data.get("arabic", "إِنَّمَا الأَعْمَالُ بِالنِّيَّاتِ")
    en_src = hadith_data.get("english", "Actions are judged by intentions.")
    seg_count = 3 if mode == "story" else (5 if mode == "short" else 8)

    prompt = (
        "You are an Islamic content scriptwriter. You MUST write in HINDI language (Devanagari script) ONLY.\n"
        f"Source: {en_src}\n\n"
        "Return ONLY valid JSON:\n"
        "{\n"
        '  "segments": [\n'
        '    {"ar": "Short Arabic phrase (EXACTLY 2 words)", "hi": "छोटा हिंदी वाक्यांश (EXACTLY 2 words)", "en": "Short English phrase (EXACTLY 2 words)"}\n'
        "  ]\n"
        "}\n"
        f'Ensure "segments" has exactly {seg_count} items. EXACTLY 2 WORDS PER LANGUAGE.'
    )

    providers = [call_gemini, call_groq, call_openrouter, call_nvidia]
    for caller_fn in providers:
        try:
            parsed = _extract_json(caller_fn(prompt))
            if parsed and parsed.get("segments"):
                return parsed
        except Exception: continue

    return {
        "segments": [
            {"ar": "إِنَّمَا الأَعْمَالُ", "hi": "हर अमल", "en": "Actions are"},
            {"ar": "بِالنِّيَّاتِ", "hi": "नीयत पर", "en": "by intentions"},
            {"ar": "قَالَ رَسُولُ", "hi": "रसूल ने", "en": "Messenger said"}
        ]
    }
