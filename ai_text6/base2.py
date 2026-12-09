import json
import re
from config9.paths3 import track_used
from ai_text6.gemini_fetching5 import call_gemini
from ai_text6.groq_fetching6 import call_groq
from ai_text6.openrouter_fetching9 import call_openrouter
from ai_text6.cohere_fetching4 import call_cohere
from ai_text6.cloudflare_fetching3 import call_cloudflare
from ai_text6.nvidia_fetching8 import call_nvidia
from ai_text6.huggingface_fetching7 import call_huggingface

def _extract_json(raw_text: str) -> dict:
    if not raw_text:
        return {}
    match = re.search(r"\{[\s\S]*\}", raw_text)
    if not match:
        return {}
    try:
        return json.loads(match.group(0))
    except Exception:
        return {}

def generate_script_bundle(hadith_data: dict, mode: str = "story") -> dict:
    track_used("ai_text6/base2.py")
    ar_src = hadith_data.get("arabic", "إِنَّمَا الأَعْمَالُ بِالنِّيَّاتِ")
    en_src = hadith_data.get("english", "Actions are judged by intentions.")
    ref = hadith_data.get("reference", "Sahih al-Bukhari")

    seg_count = 3 if mode == "story" else (5 if mode == "short" else 8)
    word_target = seg_count * 15

    prompt = (
        "You are an Islamic content scriptwriter for Hindi-speaking audiences.\n"
        f"Source Hadith/Verse ({ref}):\n"
        f"Arabic: {ar_src}\n"
        f"English: {en_src}\n\n"
        "Return ONLY valid JSON with these exact keys:\n"
        "{\n"
        '  "intro_hi": "Short engaging Hindi hook (1 sentence)",\n'
        '  "intro_en": "Short English title",\n'
        '  "intro_ar": "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ",\n'
        f'  "hindi_narration": "Natural, warm Hindi voiceover explaining the meaning and lesson in about {word_target} words.",\n'
        '  "segments": [\n'
        '    {"ar": "Short Arabic phrase", "hi": "छोटा हिंदी वाक्यांश", "en": "Short English phrase"}\n'
        "  ],\n"
        '  "outro_hi": "Short reflective Hindi closing line",\n'
        '  "cta_hi": "Short Hindi call to action like channel subscribe and share"\n'
        "}\n"
        f'Make sure "segments" has {seg_count} items, each concise (3 to 6 words per language).'
    )

    providers = [
        ("gemini", call_gemini),
        ("groq", call_groq),
        ("openrouter", call_openrouter),
        ("nvidia", call_nvidia),
        ("cohere", call_cohere),
        ("cloudflare", call_cloudflare),
        ("huggingface", call_huggingface),
    ]

    for provider_name, caller_fn in providers:
        try:
            raw = caller_fn(prompt)
            parsed = _extract_json(raw)
            if parsed and parsed.get("hindi_narration") and parsed.get("segments"):
                parsed["provider"] = provider_name
                return parsed
        except Exception:
            continue

    return {
        "provider": "fallback",
        "intro_hi": "आज की प्यारी हदीस ज़रूर सुनें।",
        "intro_en": "Today's Beautiful Hadith",
        "intro_ar": "قَالَ رَسُولُ اللَّهِ ﷺ",
        "hindi_narration": (
            f"रसूलुल्लाह सल्लल्लाहु अलैहि वसल्लम ने फरमाया: {en_src}. "
            "इसका मतलब है कि हर काम की बुनियाद हमारी नीयत पर होती है। "
            "अल्लाह हमें नेक नीयत और सही समझ की तौफ़ीक़ दे।"
        ),
        "segments": [
            {"ar": ar_src[:60], "hi": "हर अमल का दारोमदार नीयत पर है", "en": en_src[:55]},
            {"ar": "قَالَ رَسُولُ اللَّهِ ﷺ", "hi": "अल्लाह के रसूल ने फरमाया", "en": "The Messenger of Allah said"},
            {"ar": "وَفِي ذَٰلِكَ فَلْيَتَنَافَسِ الْمُتَنَافِسُونَ", "hi": "नेक कामों में आगे बढ़ो", "en": "Strive for good deeds"},
        ],
        "outro_hi": "अल्लाह हमें इस पर अमल करने की तौफ़ीक़ अता फरमाए।",
        "cta_hi": "ऐसी ही इस्लामिक वीडियो के लिए सब्सक्राइब और शेयर करें।",
    }
