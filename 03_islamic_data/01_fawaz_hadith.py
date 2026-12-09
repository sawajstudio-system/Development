import random
import requests


def fetch_fawaz_hadith() -> dict | None:
    num = random.randint(1, 42)
    url = f"https://cdn.jsdelivr.net/gh/fawazahmed0/hadith-api@1/editions/eng-nawawi/{num}.json"
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    data = resp.json()
    text = data["hadiths"][0]["text"].strip()
    return {"id": f"nawawi_{num}", "reference": f"40 Hadith Nawawi #{num}", "arabic": "", "english": text}
