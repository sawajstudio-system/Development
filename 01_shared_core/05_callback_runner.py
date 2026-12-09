import time
from typing import Any, Callable


def run_callback_chain(callbacks: list[Callable[[], Any]], retries_per_item: int = 1, delay_sec: float = 0.4, default: Any = None) -> Any:
    for fn in callbacks:
        for _ in range(retries_per_item + 1):
            try:
                result = fn()
                if result is not None and result != "" and result != []:
                    return result
            except Exception:
                time.sleep(delay_sec)
    return default
