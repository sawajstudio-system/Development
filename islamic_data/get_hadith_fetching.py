from config.paths import track_used
from islamic_data.fawaz_fetching import fetch_hadith

def get_daily_hadith() -> dict:
    track_used("islamic_data/get_hadith_fetching.py")
    return fetch_hadith()
