import os
import random
import time
from pathlib import Path
import requests

PART_CONFIG = {
    "intro": {
        "envs": ["VIDEO_RENDER_GDRIVE_F_INTRO_VIDEOS_ID"],
        "branch": "intro",
        "workflows": ["intro_generator.yml", "intro_booster.yml", "parts_booster.yml"],
    },
    "engage": {
        "envs": ["VIDEO_RENDER_GDRIVE_F_ENGAGE_VIDEOS_ID", "VIDEO_RENDER_GDRIVE_F_CTA_VIDEOS_ID"],
        "branch": "engage",
        "workflows": ["engage_generator.yml", "engage_booster.yml", "parts_booster.yml"],
    },
    "outro": {
        "envs": ["VIDEO_RENDER_GDRIVE_F_OUTRO_VIDEOS_ID"],
        "branch": "outro",
        "workflows": ["outro_generator.yml", "outro_booster.yml", "parts_booster.yml"],
    },
}


def _token() -> str | None:
    cid = os.getenv("GDRIVE_CLIENT_ID", "").strip()
    csec = os.getenv("GDRIVE_CLIENT_SECRET", "").strip()
    rtok = os.getenv("GDRIVE_REFRESH_TOKEN", "").strip()
    if not (cid and csec and rtok):
        return None
    r = requests.post(
        "https://oauth2.googleapis.com/token",
        data={"client_id": cid, "client_secret": csec, "refresh_token": rtok, "grant_type": "refresh_token"},
        timeout=30,
    )
    r.raise_for_status()
    return r.json().get("access_token")


def _dl_part(part: str, out_path: Path) -> Path | None:
    token = _token()
    if not token:
        return None
    for env_key in PART_CONFIG[part]["envs"]:
        fid = os.getenv(env_key, "").strip()
        if not fid:
            continue
        r = requests.get(
            "https://www.googleapis.com/drive/v3/files",
            headers={"Authorization": f"Bearer {token}"},
            params={
                "q": f"'{fid}' in parents and mimeType contains 'video/' and trashed = false",
                "pageSize": 20,
                "orderBy": "createdTime desc",
                "includeItemsFromAllDrives": "true",
                "supportsAllDrives": "true",
                "fields": "files(id,name)",
            },
            timeout=30,
        )
        files = r.json().get("files", []) if r.ok else []
        if not files:
            continue
        picked = random.choice(files[:8])
        dl = requests.get(
            f"https://www.googleapis.com/drive/v3/files/{picked['id']}",
            headers={"Authorization": f"Bearer {token}"},
            params={"alt": "media", "supportsAllDrives": "true"},
            timeout=180,
        )
        if dl.ok and len(dl.content) > 1000:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_bytes(dl.content)
            print(f"SHORT_GDRIVE_OK part={part} env={env_key} file={picked.get('name')}")
            return out_path
    return None


def get_part_clip(part: str, out_path: Path) -> Path | None:
    clip = _dl_part(part, out_path)
    if clip:
        return clip
    gh_token = (os.getenv("TOKEN_GITHUB") or os.getenv("GH_TOKEN") or "").strip()
    repo = (os.getenv("GITHUB_REPOSITORY") or "").strip()
    cfg = PART_CONFIG[part]
    if gh_token and repo:
        headers = {"Authorization": f"Bearer {gh_token}", "Accept": "application/vnd.github+json"}
        wfs = requests.get(f"https://api.github.com/repos/{repo}/actions/workflows", headers=headers, timeout=20)
        by_name = {Path(w.get("path", "")).name: w.get("id") for w in (wfs.json().get("workflows", []) if wfs.ok else [])}
        for wf in cfg["workflows"]:
            if wf in by_name:
                inputs = {"part": part} if wf == "parts_booster.yml" else {}
                resp = requests.post(
                    f"https://api.github.com/repos/{repo}/actions/workflows/{by_name[wf]}/dispatches",
                    headers=headers,
                    json={"ref": cfg["branch"] if wf != "parts_booster.yml" else "main", "inputs": inputs},
                    timeout=20,
                )
                if resp.status_code in (201, 204):
                    print(f"SHORT_PART_WF_TRIGGERED part={part} wf={wf}")
                    time.sleep(30)
                    clip = _dl_part(part, out_path)
                    if clip:
                        return clip
                    break
    return None


def download_random_clip_from_folder(env_key: str, out_path: Path) -> Path | None:
    key_to_part = {
        "VIDEO_RENDER_GDRIVE_F_INTRO_VIDEOS_ID": "intro",
        "VIDEO_RENDER_GDRIVE_F_CTA_VIDEOS_ID": "engage",
        "VIDEO_RENDER_GDRIVE_F_ENGAGE_VIDEOS_ID": "engage",
        "VIDEO_RENDER_GDRIVE_F_OUTRO_VIDEOS_ID": "outro",
    }
    part = key_to_part.get(env_key, "intro")
    return get_part_clip(part, out_path)
