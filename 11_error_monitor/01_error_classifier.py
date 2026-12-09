def classify_error(exc: Exception) -> str:
    return type(exc).__name__
