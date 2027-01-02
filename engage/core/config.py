from pathlib import Path
import yaml


def load_config(path: str = "engage/configs/engage_only.yml") -> dict:
    p = Path(path)
    if not p.exists():
        return {"brand": {"name": "Sawaj Studio"}}
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}
