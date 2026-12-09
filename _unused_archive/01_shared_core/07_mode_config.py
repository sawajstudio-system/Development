from 01_shared_core.06_settings import MODE_SPECS


def get_mode_config(mode: str) -> dict:
    return MODE_SPECS.get(mode, MODE_SPECS["story"])
