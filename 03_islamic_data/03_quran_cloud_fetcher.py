import random
import requests


def fetch_quran_cloud_ayah() -> dict | None:
    ayah_num = random.randint(1, 6236)
    url = f"https://api.alquran.cloud/v1/ayah/{ayah_num}/editions/quran-uthmani,en.sahih"
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    items = resp.json()["data"]
    return {
        "id": f"quran_{ayah_num}",
        "reference": f"Surah {items[0]['surah']['englishName']} ({items[0]['surah']['number']}:{items[0]['numberInSurah']})",
        "arabic": items[0]["text"],
        "english": items[1]["text"],
    }
