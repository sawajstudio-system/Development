from config.paths import track_used
from video_main.subtitle_worker import split_two_words

def _pick(chunks: list[str], idx: int, total: int) -> str:
    if not chunks:
        return ""
    return chunks[min(len(chunks) - 1, int(idx * len(chunks) / max(1, total)))]

def align_languages(ar_text: str, en_text: str, hi_text: str = "", lang_mode: str = "trilingual") -> list[dict]:
    track_used("video_main/caption_worker.py")
    ar_c = split_two_words(ar_text) or ["إنما الأعمال"]
    hi_c = split_two_words(hi_text) or ["कर्मों का"]
    en_c = split_two_words(en_text) or ["Hadith Sharif"]
    total = max(len(ar_c), len(hi_c), len(en_c))
    return [
        {"ar": _pick(ar_c, i, total), "hi": _pick(hi_c, i, total), "en": _pick(en_c, i, total)}
        for i in range(total)
    ]

def align_two_languages(ar_text: str, en_text: str) -> list[tuple[str, str]]:
    rows = align_languages(ar_text, en_text, lang_mode="bilingual")
    return [(r["ar"], r["en"]) for r in rows]
