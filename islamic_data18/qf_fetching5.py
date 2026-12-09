import random
import requests
from config9.paths3 import track_used

def fetch_quran_ayah() -> dict:
    track_used("islamic_data18/qf_fetching5.py")
    ayah_num = random.randint(1, 6236)
    url = f"https://api.alquran.cloud/v1/ayah/{ayah_num}/editions/quran-uthmani,en.sahih"
    resp = requests.get(url, timeout=15).json()
    items = resp["data"]
    return {
        "id": f"quran_{ayah_num}",
        "arabic": items[0]["text"],
        "english": items[1]["text"],
        "reference": f"Surah {items[0]['surah']['englishName']} ({items[0]['surah']['number']}:{items[0]['numberInSurah']})",
    }
