import datetime
import requests


def get_hijri_date() -> str:
    today_str = datetime.date.today().strftime("%d-%m-%Y")
    try:
        data = requests.get(f"https://api.aladhan.com/v1/gToH/{today_str}", timeout=10).json()
        hijri = data["data"]["hijri"]
        return f"{hijri['day']} {hijri['month']['en']} {hijri['year']} AH"
    except Exception:
        return "Islamic Calendar"
