import os, requests
def _tok():
    cid=os.getenv("GDRIVE_CLIENT_ID",""); csec=os.getenv("GDRIVE_CLIENT_SECRET",""); rt=os.getenv("GDRIVE_REFRESH_TOKEN","")
    if not (cid and csec and rt): return None
    try:
        return requests.post("https://oauth2.googleapis.com/token",
            data={"client_id":cid,"client_secret":csec,"refresh_token":rt,"grant_type":"refresh_token"}, timeout=30).json().get("access_token")
    except Exception: return None
def upload_to_gdrive(fp, fid="", name=None):
    tok=_tok()
    if not tok or not fid or not os.path.exists(fp): return ""
    fn=name or os.path.basename(fp); meta={"name":fn,"parents":[fid]}
    try:
        r=requests.post("https://www.googleapis.com/upload/drive/v3/files?uploadType=resumable",
            headers={"Authorization":"Bearer "+tok,"Content-Type":"application/json; charset=UTF-8"}, json=meta, timeout=30)
        loc=r.headers.get("Location")
        if not loc: return ""
        with open(fp,"rb") as f: up=requests.put(loc, data=f, headers={"Content-Type":"video/mp4"}, timeout=300)
        return up.json().get("id","") if up.status_code in (200,201) else ""
    except Exception: return ""
def download_latest(fid, out):
    tok=_tok()
    if not tok or not fid: return False
    try:
        q="'"+fid+"' in parents and mimeType contains 'video/' and trashed=false"
        r=requests.get("https://www.googleapis.com/drive/v3/files", headers={"Authorization":"Bearer "+tok},
            params={"q":q,"orderBy":"createdTime desc","pageSize":1,"fields":"files(id)"}, timeout=30)
        files=r.json().get("files",[])
        if not files: return False
        dl=requests.get("https://www.googleapis.com/drive/v3/files/"+files[0]["id"],
            headers={"Authorization":"Bearer "+tok}, params={"alt":"media"}, stream=True, timeout=180)
        if dl.status_code!=200: return False
        with open(out,"wb") as f:
            for ch in dl.iter_content(1024*256):
                if ch: f.write(ch)
        return True
    except Exception: return False
