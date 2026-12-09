from pathlib import Path


def append_error_log(message: str, log_path: Path = Path("09_render_engine/logs/errors.log")) -> None:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(message.rstrip() + "\n")
