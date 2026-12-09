import json
import re


def extract_json_object(raw_text: str) -> dict:
    if not raw_text:
        return {}
    match = re.search(r"\{[\s\S]*\}", raw_text)
    if not match:
        return {}
    try:
        parsed = json.loads(match.group(0))
        return parsed if isinstance(parsed, dict) else {}
    except Exception:
        return {}
