from __future__ import annotations

from typing import Any

from engine12.mode_runner_helper import run_mode_pipeline


def run(live_send: bool = True) -> dict[str, Any]:
    return run_mode_pipeline(mode="short", live_send=live_send)
