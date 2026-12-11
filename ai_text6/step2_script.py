import json
import os
import re
import time
import requests
from config9.paths3 import track_used

def _clean_two_words(text: str, fallback: str) -> str:
    words = [w.strip() for w in re.sub(r"\s+", " ", (text or "")).strip().split() if w.strip()]
    if len(words) >= 2:
        return f"{words[0]} {words[1]}"
    if len(words) == 1:
        fb = [w for w in fallback.split() if w]
        return f"{words[0]} {fb[-1] if fb else ''}".strip()
    return fallback

def _build_local_segments(en_src: str, ar_src: str, ref: str) -> list:
    # Fallback if all AI keys fail: splits complete English/Arabic into sequential 2-word chunks
    ar_words = [w for w in ar_src.split() if w] or ["إِنَّمَا", "الأَعْمَالُ", "بِالنِّيَّاتِ", "وَإِنَّمَا", "لِكُلِّ", "امْرِئٍ", "مَا", "نَوَى"]
    en_words = [w for w in en_src.split() if w] or ["Actions", "are", "judged", "by", "intentions", "for", "every", "person"]
    hi_bank = [
        "इस हदीस", "का पैग़ाम", "हमें सिखाता", "है कि",
        "हर अमल", "का दारोमदार", "इंसान की", "सच्ची नीयत",
        "पर होता", "है इसलिए", "अल्लाह के", "रास्ते में",
        "नेक नीयत", "के साथ", "अमल करना", "चाहिए ताकि",
        "दुनिया और", "आख़िरत में", "कामयाबी हासिल", "हो सके",
    ]
    total_chunks = max(6, (len(en_words) + 1) // 2)
    segs = []
    for i in range(total_chunks):
        a1 = ar_words[(i * 2) % len(ar_words)]
        a2 = ar_words[(i * 2 + 1) % len(ar_words)]
        e1 = en_words[(i * 2) % len(en_words)]
        e2 = en_words[(i * 2 + 1) % len(en_words)]
        h_pair = hi_bank[i % len(hi_bank)]
        segs.append({"ar": f"{a1} {a2}", "hi": h_pair, "en": f"{e1} {e2}"})
    return segs

def get_script(content: dict, mode: str = "story") -> dict:
    track_used("ai_text6/step2_script.py")
    ar_src = (content.get("arabic") or "").strip()
    en_src = (content.get("english") or "").strip()
    ref = (content.get("reference") or "Authentic Hadith").strip()

    prompt = (
        f"Reference: {ref}\n"
        f"Complete Arabic Text: {ar_src}\n"
        f"Complete English Text: {en_src}\n\n"
        "Task: Convert the ENTIRE text above into sequential 2-word subtitle segments WITHOUT skipping or cutting ANY part of the Hadith/Ayah.\n"
        "Rules:\n"
        "1. Every segment MUST have EXACTLY 2 words in 'ar' (Arabic), EXACTLY 2 words in 'hi' (natural spoken Hindi in Devanagari), and EXACTLY 2 words in 'en' (English).\n"
        "2. When all 'hi' segments are read in order from first to last, they must form a complete, meaningful Hindi explanation of the entire Hadith/Ayah.\n"
        "3. Longer Hadith/Ayah MUST produce more segments so nothing is cut.\n"
        "Return ONLY valid JSON:\n"
        "{\"segments\": [{\"ar\": \"w1 w2\", \"hi\": \"h1 h2\", \"en\": \"e1 e2\"}]}"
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
                res = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=35)
            elif prov == "groq":
                res = requests.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {key}"},
                    json={"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}]},
                    timeout=35,
                )
            else:
                res = requests.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={"Authorization": f"Bearer {key}"},
                    json={"model": "google/gemini-2.0-flash-001", "messages": [{"role": "user", "content": prompt}]},
                    timeout=35,
                )
            if res.status_code == 200:
                m = re.search(r"\{[\s\S]*\}", res.text)
                if m:
                    parsed = json.loads(m.group(0))
                    raw_segs = parsed.get("segments") or []
                    if len(raw_segs) >= 3:
                        clean_segs = []
                        for s in raw_segs:
                            ar_2 = _clean_two_words(s.get("ar", ""), "كلام الله")
                            hi_2 = _clean_two_words(s.get("hi", ""), "सच्ची बात")
                            en_2 = _clean_two_words(s.get("en", ""), "True guidance")
                            clean_segs.append({"ar": ar_2, "hi": hi_2, "en": en_2})
                        full_hi = " ".join(x["hi"] for x in clean_segs)
                        return {"hindi_narration": full_hi, "segments": clean_segs}
        except Exception:
            time.sleep(1)

    segs = _build_local_segments(en_src, ar_src, ref)
    full_hi = " ".join(x["hi"] for x in segs)
    return {"hindi_narration": full_hi, "segments": segs}
