import requests, random, json
def fetch_daily_islamic_content(used_ids):
    # 50% chance to get Quran, 50% to get Hadith
    if random.choice([True, False]):
        # Fetch REAL Quran from AlQuran Cloud
        ayah_num = random.randint(1, 6236)
        try:
            url = f"https://api.alquran.cloud/v1/ayah/{ayah_num}/editions/quran-uthmani,en.sahih"
            resp = requests.get(url, timeout=15).json()
            items = resp["data"]
            return {
                "id": f"quran_{ayah_num}",
                "arabic": items[0]["text"],
                "english": items[1]["text"],
                "reference": f"Surah {items[0]['surah']['englishName']} ({items[0]['surah']['number']}:{items[0]['numberInSurah']})"
            }
        except Exception: pass

    # Fetch REAL Hadith from Fawaz API (Nawawi 40 Hadith)
    num = random.randint(1, 42)
    try:
        en_url = f"https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/eng-nawawi/{num}.json"
        ar_url = f"https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/ara-nawawi/{num}.json"
        en_data = requests.get(en_url, timeout=15).json()
        ar_data = requests.get(ar_url, timeout=15).json()
        return {
            "id": f"nawawi_{num}",
            "arabic": ar_data["hadiths"][0]["text"],
            "english": en_data["hadiths"][0]["text"],
            "reference": f"40 Hadith Nawawi #{num}"
        }
    except Exception:
        return {"id": "fallback", "arabic": "إِنَّمَا الأَعْمَالُ بِالنِّيَّاتِ", "english": "Actions are judged by intentions.", "reference": "Sahih al-Bukhari"}
