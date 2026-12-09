import os


def get_secret(name: str, default: str = "") -> str:
    return (os.getenv(name) or default).strip()
