from pathlib import Path
import yaml
def load_config(path="short/configs/short_only.yml"):
    p = Path(path)
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {} if p.exists() else {}
