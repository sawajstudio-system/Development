def format_error_report(step: str, exc: Exception) -> str:
    return f"[{step}] {type(exc).__name__}: {exc}"
