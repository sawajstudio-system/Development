import datetime
import requests
from config9.paths3 import track_used

def get_hijri_date() -> str:
    track_used("islamic_data18/hijri_date_fetching4.py")
    today_str = datetime.date.today().strftime("%d-%m-%Y")
    try:
        resp = requests.get(f"https://api.aladhan.com/v1/gToH/{today_str}", timeout=10).json()
        hijri = resp["data"]["hijri"]
        return f"{hijri['day']} {hijri['month']['en']} {hijri['year']} AH"
    except Exception:
        return "Islamic Calendar"
