from datetime import datetime
import requests
from config.paths import track_used

def get_hijri_date() -> dict:
    now = datetime.now()
    greg = now.strftime("%Y-%m-%d")
    try:
        r = requests.get(f"https://api.aladhan.com/v1/gToH/{now.strftime('%d-%m-%Y')}", timeout=10)
        if r.status_code == 200:
            h = (r.json() or {}).get("data", {}).get("hijri", {})
            if h.get("day") and (h.get("month") or {}).get("en") and h.get("year"):
                track_used("islamic_data/hijri_date_fetching.py")
                return {"gregorian": greg, "hijri": f"{h['day']} {h['month']['en']} {h['year']} AH"}
    except Exception:
        pass
    return {"gregorian": greg, "hijri": "Islamic Date"}
