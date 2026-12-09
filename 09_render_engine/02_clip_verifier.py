from pathlib import Path


def verify_media_file(file_path: str | None) -> str | None:
    return file_path if file_path and Path(file_path).exists() else None
