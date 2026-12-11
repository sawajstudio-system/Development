import random
import requests
from config9.paths3 import track_used

def fetch_daily_islamic_content(used_ids: set | None = None) -> dict:
    track_used("islamic_data18/get_hadith_fetching3.py")
    seen = set(used_ids or set())

    # Try up to 30 fresh Quran/Hadith items not in seen
    for _ in range(30):
        if random.choice([True, False]):
            ayah_num = random.randint(1, 6236)
            item_id = f"quran_{ayah_num}"
            if item_id in seen:
                continue
            try:
                url = f"https://api.alquran.cloud/v1/ayah/{ayah_num}/editions/quran-uthmani,en.sahih"
                resp = requests.get(url, timeout=15).json()
                items = resp.get("data") or []
                if len(items) >= 2:
                    return {
                        "id": item_id,
                        "arabic": items[0]["text"].strip(),
                        "english": items[1]["text"].strip(),
                        "reference": f"Surah {items[0]['surah']['englishName']} ({items[0]['surah']['number']}:{items[0]['numberInSurah']})",
                    }
            except Exception:
                continue
        else:
            num = random.randint(1, 42)
            item_id = f"nawawi_{num}"
            if item_id in seen:
                continue
            try:
                en_url = f"https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/eng-nawawi/{num}.json"
                ar_url = f"https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/ara-nawawi/{num}.json"
                en_data = requests.get(en_url, timeout=15).json()
                ar_data = requests.get(ar_url, timeout=15).json()
                return {
                    "id": item_id,
                    "arabic": ar_data["hadiths"][0]["text"].strip(),
                    "english": en_data["hadiths"][0]["text"].strip(),
                    "reference": f"40 Hadith Nawawi #{num}",
                }
            except Exception:
                continue

    # If all candidate IDs were previously used, pick a fresh random ID outside seen if possible
    for fallback_num in range(1, 43):
        fid = f"nawawi_{fallback_num}"
        if fid not in seen:
            try:
                en_url = f"https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/eng-nawawi/{fallback_num}.json"
                ar_url = f"https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/ara-nawawi/{fallback_num}.json"
                en_data = requests.get(en_url, timeout=15).json()
                ar_data = requests.get(ar_url, timeout=15).json()
                return {
                    "id": fid,
                    "arabic": ar_data["hadiths"][0]["text"].strip(),
                    "english": en_data["hadiths"][0]["text"].strip(),
                    "reference": f"40 Hadith Nawawi #{fallback_num}",
                }
            except Exception:
                pass

    return {
        "id": f"quran_{random.randint(1, 6236)}",
        "arabic": "إِنَّ مَعَ الْعُسْرِ يُسْرًا",
        "english": "Indeed, with hardship comes ease.",
        "reference": "Surah Ash-Sharh (94:6)",
    }
