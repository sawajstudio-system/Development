import os


def fetch_qf_verse() -> dict | None:
    client_id = (os.getenv("QF_CLIENT_ID") or "").strip()
    client_secret = (os.getenv("QF_CLIENT_SECRET") or "").strip()
    env = (os.getenv("QF_ENV") or "").strip()
    if not (client_id and client_secret and env):
        return None
    return None
