import random
from config9.paths3 import track_used
from islamic_data18.fawaz_fetching2 import fetch_fawaz_hadith
from islamic_data18.qf_fetching5 import fetch_quran_ayah
from islamic_data18.ummah_fetching6 import fetch_ummah_backup
from islamic_data18.hijri_date_fetching4 import get_hijri_date

def fetch_daily_islamic_content(used_ids: set) -> dict:
    track_used("islamic_data18/get_hadith_fetching3.py")
    fetchers = [fetch_fawaz_hadith, fetch_quran_ayah]
    random.shuffle(fetchers)
    for fn in fetchers:
        for _ in range(3):
            try:
                entry = fn()
                if entry and entry.get("id") not in used_ids:
                    entry["hijri"] = get_hijri_date()
                    return entry
            except Exception:
                continue
    backup = fetch_ummah_backup()
    backup["hijri"] = get_hijri_date()
    return backup
