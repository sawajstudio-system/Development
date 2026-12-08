from config.paths import track_used
def format_city_badge(city: str = "", region: str = "", prefix: str = "City") -> str:
    track_used("cta_3_to_5sec/city_worker.py")
    c, r = (city or "").strip(), (region or "").strip()
    if c and r:
        return f"{prefix}: {c}, {r}"
    return f"{prefix}: {c}" if c else ""
