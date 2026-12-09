def record_step_status(state: dict, step: str, ok: bool, detail: str = "") -> dict:
    state[step] = {"ok": ok, "detail": detail}
    return state
