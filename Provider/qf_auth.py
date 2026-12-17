"""Provider: Qianfan / QF auth helper."""
import os


def get_qf_token() -> str:
    return (os.getenv("QF_API_KEY") or os.getenv("QIANFAN_API_KEY") or "").strip()


def run(*args, **kwargs):
    return {"configured": bool(get_qf_token())}
