import os
import random
import requests

BRAND_NAME = "Sawaj Studio"

CURATED = [
    (
        "Sahih al-Bukhari 6018",
        "خيركم من تعلم القرآن وعلمه",
        "तुम में सबसे बेहतर वह है जो क़ुरआन सीखे और सिखाए।",
        "Best learn and teach Quran",
    ),
    (
        "Sahih Muslim 2564",
        "إن الله لا ينظر إلى صوركم",
        "अल्लाह तुम्हारे दिल और अमल देखता है।",
        "Allah sees hearts and deeds",
    ),
    (
        "Jami at-Tirmidhi 1956",
        "تبسمك في وجه أخيك صدقة",
        "मुस्कुराना भी सदक़ा है।",
        "Smiling is charity",
    ),
]

EDITIONS = [
    ("eng-bukhari", "ara-bukhari", "Sahih al-Bukhari"),
    ("eng-muslim", "ara-muslim", "Sahih Muslim"),
    ("eng-tirmidhi", "ara-tirmidhi", "Jami at-Tirmidhi"),
]


def fetch_hadees_story() -> dict:
    base_ref, ar, hi, en = random.choice(CURATED)
    ref = f"{base_ref} #{random.randint(10, 99)}"

    en_ed, ar_ed, label = random.choice(EDITIONS)
    num = random.randint(1, 200)
    try:
        en_r = requests.get(
            f"https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/{en_ed}/{num}.json",
            timeout=15,
        )
        ar_r = requests.get(
            f"https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/{ar_ed}/{num}.json",
            timeout=15,
        )
        if en_r.ok and ar_r.ok:
            en_txt = " ".join((en_r.json().get("hadiths", [{}])[0].get("text") or "").split())
            ar_txt = " ".join((ar_r.json().get("hadiths", [{}])[0].get("text") or "").split())
            if en_txt and ar_txt:
                ref = f"{label} #{num}"
                ar = " ".join(ar_txt.split()[:6]) or ar
                en = " ".join(en_txt.split()[:6]) or en
    except Exception as e:
        print(f"HADEES_API_FALLBACK: {e}")

    narration = (
        f"सवाज स्टूडियो की हदीस स्टोरी। {ref}। {hi} "
        f"सच्ची नियत, सब्र और अच्छे अख़लाक़ से ज़िंदगी संवरती है। सवाज स्टूडियो के साथ जुड़े रहें।"
    )
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if key:
        try:
            prompt = (
                f"Write a calm 45s Hindi voiceover (~105 words) for {BRAND_NAME} "
                f"based on {ref} ({en}). Plain Hindi only."
            )
            r = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={key}",
                json={"contents": [{"parts": [{"text": prompt}]}]},
                timeout=35,
            )
            if r.ok:
                txt = (
                    r.json()
                    .get("candidates", [{}])[0]
                    .get("content", {})
                    .get("parts", [{}])[0]
                    .get("text", "")
                    .strip()
                )
                if len(txt.split()) >= 50:
                    narration = txt
                    print("STORY_LLM_USED=gemini")
        except Exception as e:
            print(f"HADEES_LLM_FALLBACK: {e}")

    return {"ref": ref, "arabic": ar, "hindi": hi, "english": en, "narration": narration}
