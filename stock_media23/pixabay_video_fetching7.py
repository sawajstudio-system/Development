from __future__ import annotations

import json
import logging
import os
import urllib.parse
import urllib.request
from pathlib import Path

logger = logging.getLogger(__name__)


def _download_file(url: str, dest: Path, timeout: int = 60, min_bytes: int = 10240) -> bool:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 SawajStudio/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = getattr(resp, "status", 200)
            data = resp.read()
    except Exception as exc:
        logger.warning("Pixabay video download failed: %s", exc)
        return False
    if status != 200 or len(data) < min_bytes:
        return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return True


def fetch_pixabay_video(
    query: str,
    out_path: str | Path,
    api_key: str | None = None,
    orientation: str = "portrait",
    per_page: int = 6,
    min_bytes: int = 10240,
) -> bool:
    key = (api_key or os.getenv("PIXABAY_API_KEY") or "").strip()
    clean_query = (query or "").strip()
    if not key or not clean_query:
        return False

    params = urllib.parse.urlencode({"key": key, "q": clean_query, "per_page": per_page})
    url = f"https://pixabay.com/api/videos/?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 SawajStudio/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            payload = json.loads(resp.read().decode("utf-8", errors="replace"))
    except Exception as exc:
        logger.warning("Pixabay search failed for '%s': %s", clean_query, exc)
        return False

    orient = "landscape" if str(orientation).lower() == "landscape" else "portrait"
    target = Path(out_path)
    for hit in payload.get("hits") or []:
        videos = hit.get("videos") or {}
        for quality in ("large", "medium", "small", "tiny"):
            vinfo = videos.get(quality) or {}
            w = int(vinfo.get("width") or 0)
            h = int(vinfo.get("height") or 0)
            if orient == "portrait" and w > 0 and h > 0 and h < w:
                continue
            if orient == "landscape" and w > 0 and h > 0 and w < h:
                continue
            link = vinfo.get("url")
            if link and _download_file(link, target, min_bytes=min_bytes):
                return True
    return False
