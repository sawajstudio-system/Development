import random, requests
from config.paths import track_used
from engine.history_worker import is_hadith_used, mark_hadith_used

BOOKS = [("bukhari", "Sahih al-Bukhari"), ("muslim", "Sahih Muslim"), ("tirmidhi", "Jami at-Tirmidhi"), ("abudawud", "Sunan Abi Dawud")]
FALLBACK_HADITH = {"book": "Sahih al-Bukhari", "number": "1", "arabic": "إِنَّمَا الأَعْمَالُ بِالنِّيَّاتِ", "english": "The reward of deeds depends upon the intentions."}

def fetch_hadith() -> dict:
    for code, name in random.sample(BOOKS, len(BOOKS)):
        for _ in range(6):
            num = random.randint(1, 500)
            uid = f"{code}:{num}"
            if is_hadith_used(uid):
                continue
            try:
                r = requests.get(f"https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/eng-{code}/{num}.json", timeout=12)
                if r.status_code == 200:
                    data = r.json() or {}
                    hadiths = data.get("hadiths")
                    txt = hadiths[0].get("text", "") if isinstance(hadiths, list) and hadiths else data.get("text", "")
                    cleaned = " ".join((txt or "").split()).strip()
                    if cleaned and 20 <= len(cleaned) <= 900:
                        mark_hadith_used(uid)
                        track_used("islamic_data/fawaz_fetching.py")
                        return {"book": name, "number": str(num), "english": cleaned, "arabic": ""}
            except Exception:
                continue
    return dict(FALLBACK_HADITH)
