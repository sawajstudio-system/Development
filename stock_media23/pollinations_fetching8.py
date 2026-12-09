from __future__ import annotations

import logging
import urllib.parse
import urllib.request
from pathlib import Path

logger = logging.getLogger(__name__)


def fetch_pollinations_image(
    prompt: str,
    out_path: str | Path,
    width: int = 1080,
    height: int = 1920,
    model: str = "flux",
    seed: int = 42,
    timeout: int = 45,
    min_bytes: int = 2048,
) -> bool:
    """Download a Pollinations image and verify status + non-empty image bytes."""
    clean_prompt = (prompt or "").strip()
    if not clean_prompt:
        return False

    encoded = urllib.parse.quote(clean_prompt)
    url = (
        f"https://image.pollinations.ai/prompt/{encoded}"
        f"?width={int(width)}&height={int(height)}&model={urllib.parse.quote(model)}&seed={int(seed)}&nologo=true"
    )
    target = Path(out_path)
    target.parent.mkdir(parents=True, exist_ok=True)

    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 SawajStudio/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
  status = getattr(resp, "status", 200)
  ctype = (resp.headers.get("Content-Type") or "").lower()
  data = resp.read()
    except Exception as exc:
        logger.warning("Pollinations request failed: %s", exc)
        return False

    if status != 200 or len(data) < min_bytes:
        logger.warning("Invalid Pollinations response status=%s bytes=%s ctype=%s", status, len(data), ctype)
        return False

    if "text/html" in ctype or data.lstrip().startswith(b"<!DOCTYPE") or data.lstrip().startswith(b"<html"):
        logger.warning("Pollinations returned HTML error page instead of image")
        return False

    target.write_bytes(data)
    return True
