from pathlib import Path


def track_used(rel_path: str, log_file: Path = Path("09_render_engine/logs/used_files.log")) -> None:
    try:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        existing = set()
        if log_file.exists():
            existing = {
                line.strip()
                for line in log_file.read_text(encoding="utf-8").splitlines()
                if line.strip()
            }
        normalized = rel_path.replace("\\", "/").lstrip("./")
        if normalized and normalized not in existing:
            with log_file.open("a", encoding="utf-8") as handle:
                handle.write(normalized + "\n")
    except Exception:
        pass
