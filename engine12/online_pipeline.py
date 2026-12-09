"""Online pipeline orchestrator for Sawaj Studio."""
from __future__ import annotations

import importlib
import json
from pathlib import Path
from typing import Any, Callable, Dict, List


HISTORY_PATH = Path("engine12/state12.1/used_history1.json")


class OnlinePipelineError(RuntimeError):
    """Raised when a required online module or live call fails."""


def load_history() -> Dict[str, Any]:
    if not HISTORY_PATH.exists():
        return {"used_ids": [], "used_hashes": [], "entries": []}
    data = json.loads(HISTORY_PATH.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return {"used_ids": [], "used_hashes": [], "entries": []}
    data.setdefault("used_ids", [])
    data.setdefault("used_hashes", [])
    data.setdefault("entries", [])
    return data


def save_history(data: Dict[str, Any]) -> None:
    HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    HISTORY_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def require_callable(module_candidates: List[str], fn_candidates: List[str]) -> Callable[..., Any]:
    last_err: Exception | None = None
    for mod_name in module_candidates:
        try:
            mod = importlib.import_module(mod_name)
        except Exception as exc:
            last_err = exc
            continue
        for fn_name in fn_candidates:
            fn = getattr(mod, fn_name, None)
            if callable(fn):
                return fn
    raise OnlinePipelineError(
        f"Missing live callable in modules={module_candidates} functions={fn_candidates}: {last_err}"
    )


def run_online_mode(mode: str, duration_sec: int, width: int, height: int) -> Dict[str, Any]:
    history = load_history()

    fetch_islamic = require_callable(
        ["islamic_data18", "islamic_data18.__init__"],
        ["fetch_online_content", "get_online_content", "fetch_content", "get_content"],
    )
    generate_ai_script = require_callable(
        ["ai_text6", "ai_text6.__init__"],
        ["generate_online_script", "generate_script", "build_script_bundle", "create_script"],
    )
    synthesize_tts = require_callable(
        ["tts_voice25", "tts_voice25.__init__"],
        ["synthesize_online", "generate_tts", "synthesize_speech", "text_to_speech"],
    )
    fetch_stock_media = require_callable(
        ["stock_media23", "stock_media23.__init__"],
        ["fetch_online_media", "fetch_media", "get_media", "search_media"],
    )

    islamic_item = fetch_islamic(mode=mode, history=history, offline_allowed=False)
    if not islamic_item:
        raise OnlinePipelineError("Online Islamic data fetch returned empty result.")

    script_bundle = generate_ai_script(
        content=islamic_item,
        mode=mode,
        languages=["hi", "en", "ar"],
        offline_allowed=False,
    )
    if not script_bundle:
        raise OnlinePipelineError("Online AI script generation returned empty result.")

    audio_asset = synthesize_tts(
        script=script_bundle,
        language="hi",
        mode=mode,
        offline_allowed=False,
    )
    if not audio_asset:
        raise OnlinePipelineError("Online TTS synthesis returned empty result.")

    media_assets = fetch_stock_media(
        query=script_bundle,
        mode=mode,
        width=width,
        height=height,
        duration_sec=duration_sec,
        offline_allowed=False,
    )
    if not media_assets:
        raise OnlinePipelineError("Online stock media fetch returned empty result.")

    item_id = str(islamic_item.get("id") or islamic_item.get("reference") or f"{mode}-live")
    if item_id not in history["used_ids"]:
        history["used_ids"].append(item_id)
    history["entries"].append({"mode": mode, "id": item_id})
    save_history(history)

    return {
        "mode": mode,
        "duration_sec": duration_sec,
        "width": width,
        "height": height,
        "content": islamic_item,
        "script": script_bundle,
        "audio": audio_asset,
        "media": media_assets,
        "strict_online": True,
    }
