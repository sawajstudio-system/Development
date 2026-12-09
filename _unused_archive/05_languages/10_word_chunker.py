import re


def split_two_words(text: str) -> list[str]:
    clean = re.sub(r"[*_`#\"'“”‘’:/\\|<>~\[\]{}()]+", " ", text or "")
    words = re.sub(r"\s+", " ", clean).strip().split()
    return [" ".join(words[i : i + 2]) for i in range(0, len(words), 2)]
