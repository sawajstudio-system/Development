from __future__ import annotations

PALETTE = [
    (250, 204, 21),
    (56, 189, 248),
    (74, 222, 128),
    (251, 146, 60),
    (192, 132, 252),
    (244, 114, 182),
]


def two_word_typing_steps(text: str, total_sec: float, fps: int = 4) -> list[dict]:
    words = [w.strip() for w in (text or "").replace("।", " ").split() if w.strip()] or ["Sawaj", "Studio"]
    windows = []
    for i, w in enumerate(words):
        c_curr = PALETTE[(i * 2) % len(PALETTE)]
        if i == 0:
            windows.append([(w, c_curr)])
        else:
            c_prev = PALETTE[(i * 2 + 3) % len(PALETTE)]
            windows.append([(words[i - 1], c_prev), (w, c_curr)])
    repeat = max(1, int(round(max(0.35, total_sec / max(len(windows), 1)) * fps)))
    return [{"repeat": repeat, "items": win} for win in windows]
