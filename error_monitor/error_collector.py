from config.paths import LOGS_DIR, track_used
from error_monitor.error_classifier import classify_error

def record_error(step: str, err: str):
    track_used("error_monitor/error_collector.py")
    kind = classify_error(err)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    with (LOGS_DIR / "errors.log").open("a", encoding="utf-8") as f:
        f.write(f"[{step}][{kind}] {err}\n")
