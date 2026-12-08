from config.paths import track_used
from error_monitor.error_collector import record_error

def report_error(step: str, exc: Exception):
    track_used("error_monitor/error_reporter.py")
    record_error(step, str(exc))
