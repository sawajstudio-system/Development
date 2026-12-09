from 05_languages.10_word_chunker import split_two_words


def align_three_languages(ar_text: str, hi_text: str, en_text: str) -> list[tuple[str, str, str]]:
    hi_chunks = split_two_words(hi_text) or ["हदीस शरीफ़"]
    ar_chunks = split_two_words(ar_text) or ["إنما الأعمال"]
    en_chunks = split_two_words(en_text) or ["Hadith Sharif"]
    total = len(hi_chunks)
    aligned = []
    for idx in range(total):
        a_item = ar_chunks[min(len(ar_chunks) - 1, int(idx * len(ar_chunks) / total))]
        e_item = en_chunks[min(len(en_chunks) - 1, int(idx * len(en_chunks) / total))]
        aligned.append((a_item, hi_chunks[idx], e_item))
    return aligned
