from islamic_data18.get_hadith_fetching3 import fetch_daily_islamic_content
def fetch_online_content(mode=None, history=None, offline_allowed=False):
    used = set(history.get("used_ids", [])) if history else set()
    return fetch_daily_islamic_content(used)
