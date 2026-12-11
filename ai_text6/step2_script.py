import json
import os
import re
import time
import requests
from config9.paths3 import track_used

def _two_words(text: str, fallback: str) -> str:
    words = [w.strip() for w in (text or "").replace("\n", " ").split() if w.strip()]
    if len(words) >= 2:
        return f"{words[0]} {words[1]}"
    if len(words) == 1:
        fb_words = [w for w in fallback.split() if w]
        return f"{words[0]} {fb_words[-1] if fb_words else ''}".strip()
    return fallback

def get_script(content: dict, mode: str = "story") -> dict:
    track_used("ai_text6/step2_script.py")
    ar_src = content.get("arabic", "")
    en_src = content.get("english", "")
    ref = content.get("reference", "")

    min_segs = {"story": 10, "short": 14, "long": 24}.get(mode, 12)
    prompt = (
        f"Reference: {ref}\n"
        f"Original text: {en_src}\n"
        f"Arabic text: {ar_src}\n\n"
        "Write a complete, faithful Hindi narration in Devanagari explaining the entire text without cutting its meaning. "
        f"Also split it into at least {min_segs} segments. "
        "Each segment MUST contain EXACTLY 2 words in 'ar', EXACTLY 2 words in 'hi', and EXACTLY 2 words in 'en'. "
        "Return ONLY valid JSON: {\"hindi_narration\": \"...\", \"segments\": [{\"ar\": \"w1 w2\", \"hi\": \"h1 h2\", \"en\": \"e1 e2\"}]}"
    )

    providers = [
        ("gemini", os.getenv("GEMINI_API_KEY", "").strip()),
        ("groq", os.getenv("GROQ_API_KEY", "").strip()),
        ("openrouter", os.getenv("OPENROUTER_API_KEY", "").strip()),
    ]
    for prov, key in providers:
        if not key:
            continue
        try:
            if prov == "gemini":
                url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={key}"
                res = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=30)
            elif prov == "groq":
                res = requests.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {key}"},
                    json={"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}]},
                    timeout=30,
                )
            else:
                res = requests.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={"Authorization": f"Bearer {key}"},
                    json={"model": "google/gemini-2.0-flash-001", "messages": [{"role": "user", "content": prompt}]},
                    timeout=30,
                )
            if res.status_code == 200:
                m = re.search(r"\{[\s\S]*\}", res.text)
                if m:
                    data = json.loads(m.group(0))
                    narration = (data.get("hindi_narration") or "").strip()
                    raw_segs = data.get("segments") or []
                    if narration and raw_segs:
                        clean_segs = [
                            {
                                "ar": _two_words(s.get("ar", ""), "كلام الله"),
                                "hi": _two_words(s.get("hi", ""), "सच्ची बात"),
                                "en": _two_words(s.get("en", ""), "True guidance"),
                            }
                            for s in raw_segs
                        ]
                        return {"hindi_narration": narration, "segments": clean_segs}
        except Exception:
            time.sleep(1)

    fallback_narration = (
        f"{ref} की इस शिक्षा में कहा गया है: {en_src}। "
        "हमें इस संदेश को पूरी गहराई से समझना चाहिए और अपनी ज़िंदगी में नेकी, ईमानदारी और सही नीयत के साथ अमल करना चाहिए।"
    )
    fallback_segs = [
        {"ar": "إِنَّمَا الأَعْمَالُ", "hi": "हर अमल", "en": "Actions are"},
        {"ar": "بِالنِّيَّاتِ", "hi": "नीयत पर", "en": "by intentions"},
        {"ar": "قَالَ رَسُولُ", "hi": "रसूल ने", "en": "Messenger said"},
        {"ar": "اللَّهِ صَلَّى", "hi": "अल्लाह की", "en": "Allah's grace"},
        {"ar": "عَلَيْهِ وَسَلَّمَ", "hi": "उन पर", "en": "upon him"},
        {"ar": "كُلُّ امْرِئٍ", "hi": "हर इंसान", "en": "Every person"},
        {"ar": "مَا نَوَى", "hi": "जो चाहे", "en": "what intends"},
        {"ar": "طَرِيقُ الْهُدَى", "hi": "हिदायत का", "en": "Path of"},
        {"ar": "نُورٌ وَهُدًى", "hi": "रोशनी और", "en": "Light and"},
        {"ar": "ذِكْرُ اللَّهِ", "hi": "अल्लाह का", "en": "Remembrance of"},
    ]
    return {"hindi_narration": fallback_narration, "segments": fallback_segs}
