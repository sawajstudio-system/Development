import os
import random
import requests

BRAND_NAME = "Sawaj Studio"

THEMES = [
    {
        "theme": "Sabr aur Shukr",
        "ref": "Sahih Muslim 2999",
        "arabic": "عجبا لأمر المؤمن",
        "english": "Faith brings patience and gratitude",
        "hook": "क्या आपने कभी सोचा है कि मुश्किल वक़्त में सबसे बड़ी ताक़त क्या होती है?",
        "act1": "सवाज स्टूडियो की इस कहानी में हम समझेंगे कि सब्र और शुक्र कैसे इंसान के दिल को संभालते हैं। जब हालात हमारे हिसाब से न हों, तब भी भरोसा टूटने न देना ही असली कामयाबी है।",
        "act2": "रोज़मर्रा की ज़िंदगी में छोटी-छोटी परेशानियाँ आती हैं, लेकिन जो इंसान हर हाल में अल्लाह का शुक्र अदा करता है, उसके लिए नए रास्ते अपने आप खुलने लगते हैं।",
        "closing": "अपनी नीयत साफ़ रखें, दूसरों के लिए आसानी बनें, और सवाज स्टूडियो के साथ जुड़े रहें।",
    },
    {
        "theme": "Niyat aur Ikhlas",
        "ref": "Sahih al-Bukhari 1",
        "arabic": "إنما الأعمال بالنيات",
        "english": "Actions are judged by intentions",
        "hook": "असली क़ीमत दिखावे की नहीं, उस नीयत की होती है जो कोई नहीं देखता।",
        "act1": "सवाज स्टूडियो की आज की हदीस स्टोरी हमें याद दिलाती है कि हर अमल का दारोमदार नीयत पर है। जब काम सिर्फ़ भलाई और रज़ा के लिए हो, तो उसका असर भी गहरा होता है।",
        "act2": "शोर और तारीफ़ की दौड़ में अक्सर हम भूल जाते हैं कि चुपचाप की गई नेकी सबसे ज़्यादा टिकाऊ होती है। आज ही अपने किसी एक काम को बेहतर इरादे से करें।",
        "closing": "सच्चाई और सादगी को अपनाएं। यह वीडियो पसंद आया हो तो आगे ज़रूर शेयर करें।",
    },
    {
        "theme": "Husn-e-Akhlaq",
        "ref": "Jami at-Tirmidhi 2003",
        "arabic": "حسن الخلق يذيب الخطايا",
        "english": "Good character elevates every soul",
        "hook": "एक नरम लफ़्ज़ और सच्ची मुस्कान किसी का पूरा दिन बदल सकती है।",
        "act1": "सवाज स्टूडियो में आज बात अख़लाक़ की। तराज़ू में सबसे भारी चीज़ अच्छा बर्ताव है। गुस्से के बीच दिया गया शांत जवाब रिश्तों को टूटने से बचाता है।",
        "act2": "हर दिन हमें ऐसे लोग मिलते हैं जो थके होते हैं या खामोश होते हैं। हमारी थोड़ी सी हमदर्दी और अदब उनके लिए बड़ी राहत बन सकती है।",
        "closing": "बेहतर बनें, बेहतर सिखाएं — सवाज स्टूडियो के साथ।",
    },
]


def build_story_acts() -> list[dict]:
    pack = random.choice(THEMES)
    code = random.randint(1000, 9999)
    ref = f"{pack['ref']} #{code}"

    prompt = (
        f"Write 3 Hindi voiceover acts for {BRAND_NAME} on theme '{pack['theme']}' ({pack['ref']}). "
        f"Act 1 (Hook + Hadees meaning): ~45 Hindi words. "
        f"Act 2 (Real life story & reflection): ~65 Hindi words. "
        f"Act 3 (Practical lesson & closing): ~45 Hindi words. "
        f"Separate acts with |||. Return only Hindi spoken text."
    )
    calls = [
        ("gemini", "GEMINI_API_KEY", lambda k: requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={k}",
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=45,
        )),
        ("groq", "GROQ_API_KEY", lambda k: requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {k}"},
            json={"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}]},
            timeout=45,
        )),
        ("openrouter", "OPENROUTER_API_KEY", lambda k: requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {k}"},
            json={"model": "meta-llama/llama-3.3-70b-instruct:free", "messages": [{"role": "user", "content": prompt}]},
            timeout=45,
        )),
    ]
    for name, env_key, fn in calls:
        key = os.getenv(env_key, "").strip()
        if not key:
            continue
        try:
            r = fn(key)
            if not r.ok:
                continue
            data = r.json()
            txt = (
                data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                if name == "gemini"
                else data.get("choices", [{}])[0].get("message", {}).get("content", "")
            )
            parts = [p.strip() for p in (txt or "").split("|||") if p.strip()]
            if len(parts) == 3 and all(len(p.split()) >= 20 for p in parts):
                print(f"SHORT_STORY_LLM={name}")
                return [
                    {"label": f"{BRAND_NAME} • Hook", "ref": ref, "arabic": pack["arabic"], "english": pack["english"], "text": parts[0]},
                    {"label": f"{BRAND_NAME} • Story", "ref": ref, "arabic": pack["arabic"], "english": pack["english"], "text": parts[1]},
                    {"label": f"{BRAND_NAME} • Lesson", "ref": ref, "arabic": pack["arabic"], "english": pack["english"], "text": parts[2]},
                ]
        except Exception as e:
            print(f"SHORT_STORY_LLM_FAIL {name}: {e}")

    print("SHORT_STORY_LLM=curated_3act")
    return [
        {"label": f"{BRAND_NAME} • Hook", "ref": ref, "arabic": pack["arabic"], "english": pack["english"], "text": f"{pack['hook']} {pack['act1']}"},
        {"label": f"{BRAND_NAME} • Story", "ref": ref, "arabic": pack["arabic"], "english": pack["english"], "text": pack["act2"]},
        {"label": f"{BRAND_NAME} • Lesson", "ref": ref, "arabic": pack["arabic"], "english": pack["english"], "text": pack["closing"]},
    ]
