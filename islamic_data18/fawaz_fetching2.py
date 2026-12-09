import random
import requests
from config9.paths3 import track_used

def fetch_fawaz_hadith() -> dict:
    track_used("islamic_data18/fawaz_fetching2.py")
    num = random.randint(1, 42)
    en_url = f"https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/eng-nawawi/{num}.json"
    ar_url = f"https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/ara-nawawi/{num}.json"
    en_data = requests.get(en_url, timeout=15).json()
    ar_data = requests.get(ar_url, timeout=15).json()
    return {
        "id": f"nawawi_{num}",
        "arabic": ar_data["hadiths"][0]["text"],
        "english": en_data["hadiths"][0]["text"],
        "reference": f"40 Hadith Nawawi #{num}",
    }
