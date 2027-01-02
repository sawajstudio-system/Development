from pathlib import Path
import yaml
def load_config(path="story/configs/story_only.yml"):
    p = Path(path)
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {} if p.exists() else {}
