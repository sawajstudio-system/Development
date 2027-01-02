import os
import random
import requests

BRAND_NAME = "Sawaj Studio"

TOPICS = [
    {
        "theme": "Sabr, Shukr aur Dil ka Sukoon",
        "ref": "Sahih Muslim 2999",
        "arabic": "عجبا لأمر المؤمن",
        "english": "Patience and gratitude bring peace",
        "acts": [
            "सवाज स्टूडियो की इस लंबी हदीस कहानी में आपका स्वागत है। आज हम समझेंगे कि सब्र और शुक्र कैसे इंसान के दिल को हर तूफ़ान में संभालते हैं।",
            "रसूलुल्लाह सल्लल्लाहु अलैहि वसल्लम ने फ़रमाया कि मोमिन का मामला हैरान करने वाला है; खुशी मिले तो शुक्र और तकलीफ़ आए तो सब्र — दोनों उसके हक़ में बेहतर हैं।",
            "आज की भागदौड़ में हम अक्सर नतीजों से पहले घबरा जाते हैं। लेकिन जो इंसान अपने अमल पर कायम रहता है, वक्त उसके लिए नए दरवाज़े खोलता है।",
            "आख़िर में एक ही बात याद रखें: नीयत को पाक रखिए, ज़बान में नरमी लाइए, और सवाज स्टूडियो के साथ हर दिन कुछ बेहतर सीखते रहिए।",
        ],
    },
    {
        "theme": "Niyat, Ikhlas aur Kirdar",
        "ref": "Sahih al-Bukhari 1",
        "arabic": "إنما الأعمال بالنيات",
        "english": "Every deed follows its intention",
        "acts": [
            "सवाज स्टूडियो में आज की खास पेशकश नीयत और इख़लास पर है। दुनिया चाहे जो भी देखे, असली तराज़ू दिल के इरादे को तौलता है।",
            "सहीह बुखारी की पहली हदीस हमें सिखाती है कि आमाल का दारोमदार नियतों पर है। बिना सच्ची नीयत के बड़ा काम भी अधूरा है।",
            "जब हम दूसरों की मदद बिना किसी दिखावे के करते हैं, तो वही अमल हमारी सबसे बड़ी पूंजी बनता है और समाज में भरोसा पैदा करता है।",
            "अपना किरदार मज़बूत बनाइए, दुआ और अमल को साथ रखिए, और यह पैग़ाम उन तक ज़रूर पहुँचाइए जिन्हें इसकी ज़रूरत है।",
        ],
    },
    {
        "theme": "Husn-e-Akhlaq aur Rishton ki Hifazat",
        "ref": "Jami at-Tirmidhi 2003",
        "arabic": "حسن الخلق يذيب الخطايا",
        "english": "Good character protects every bond",
        "acts": [
            "सवाज स्टूडियो की इस कहानी का विषय है हुस्न-ए-अख़लाक़। एक अच्छा बर्ताव घर, समाज और रिश्तों को जोड़कर रखता है।",
            "जामे तिर्मिज़ी की रिवायत के मुताबिक़ क़यामत के दिन सबसे भारी चीज़ अच्छा अख़लाक़ होगा। नरमी इंसान को छोटा नहीं, और बड़ा बनाती है।",
            "गुस्से के पल में खामोश रह जाना और सही वक़्त पर माफ़ कर देना कई रिश्तों को टूटने से बचा लेता है।",
            "सवाज स्टूडियो के साथ जुड़े रहें — हर दिन एक नई सोच, एक साफ़ पैग़ाम और बेहतर ज़िंदगी की तरफ़ एक क़दम।",
        ],
    },
]


def build_long_acts() -> list[dict]:
    pack = random.choice(TOPICS)
    code = random.randint(1000, 9999)
    ref = f"{pack['ref']} #{code}"

    prompt = (
        f"Write 4 Hindi voiceover acts for {BRAND_NAME} on topic '{pack['theme']}' ({pack['ref']}). "
        f"Total length should feel like a calm 3.5-4.5 minute long-form story (around 65-85 Hindi words per act). "
        f"Separate the 4 acts with |||. Return only Hindi spoken text."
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
            if len(parts) == 4 and all(len(p.split()) >= 20 for p in parts):
                print(f"LONG_STORY_LLM={name}")
                labels = [
                    f"{BRAND_NAME} • Act 1",
                    f"{BRAND_NAME} • Act 2",
                    f"{BRAND_NAME} • Act 3",
                    f"{BRAND_NAME} • Act 4",
                ]
                return [
                    {"label": lbl, "ref": ref, "arabic": pack["arabic"], "english": pack["english"], "text": p}
                    for lbl, p in zip(labels, parts)
                ]
        except Exception as e:
            print(f"LONG_STORY_LLM_FAIL {name}: {e}")

    print("LONG_STORY_LLM=curated_4act")
    labels = [
        f"{BRAND_NAME} • Act 1",
        f"{BRAND_NAME} • Act 2",
        f"{BRAND_NAME} • Act 3",
        f"{BRAND_NAME} • Act 4",
    ]
    return [
        {"label": lbl, "ref": ref, "arabic": pack["arabic"], "english": pack["english"], "text": txt}
        for lbl, txt in zip(labels, pack["acts"])
    ]
