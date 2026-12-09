import json
import urllib.parse
import urllib.request
from 01_shared_core.01_env_secret_loader import get_secret


def refresh_gdrive_access_token() -> str | None:
    client_id = get_secret("GDRIVE_CLIENT_ID")
    client_secret = get_secret("GDRIVE_CLIENT_SECRET")
    refresh_token = get_secret("GDRIVE_REFRESH_TOKEN")
    if not (client_id and client_secret and refresh_token):
        return None
    payload = urllib.parse.urlencode({
        "client_id": client_id,
        "client_secret": client_secret,
        "refresh_token": refresh_token,
        "grant_type": "refresh_token",
    }).encode("utf-8")
    req = urllib.request.Request("https://oauth2.googleapis.com/token", data=payload, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8")).get("access_token")
