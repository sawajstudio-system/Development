import json, os, urllib.parse, urllib.request
from config.paths import track_used

def get_access_token() -> str | None:
    cid = os.getenv("GDRIVE_CLIENT_ID", "")
    csec = os.getenv("GDRIVE_CLIENT_SECRET", "")
    rtok = os.getenv("GDRIVE_REFRESH_TOKEN", "")
    if not (cid and csec and rtok):
        return None
    data = urllib.parse.urlencode({"client_id": cid, "client_secret": csec, "refresh_token": rtok, "grant_type": "refresh_token"}).encode()
    req = urllib.request.Request("https://oauth2.googleapis.com/token", data=data, method="POST")
    tok = json.loads(urllib.request.urlopen(req, timeout=30).read().decode()).get("access_token")
    if tok:
        track_used("gdrive_upload/gdrive_auth_worker.py")
    return tok
