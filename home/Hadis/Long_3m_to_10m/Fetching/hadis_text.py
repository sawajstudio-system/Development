"""Hadis Long Fetching: hadis_text bundle."""

from home.Hadis.Long_3m_to_10m.Fetching import Arabi, English, Hindi


def build_trilingual_hadis(collection: str = "bukhari", hadis_number: int = 1) -> dict:
    raw = Arabi.fetch_arabi(collection=collection, hadis_number=hadis_number)
    arabic_text = str(raw.get("arabic") or raw.get("text") or "").strip()
    english_text = English.fetch_english(arabic_text) if arabic_text else ""
    hindi_text = Hindi.fetch_hindi(english_text or arabic_text) if (english_text or arabic_text) else ""
    return {
        "collection": collection,
        "hadis_number": hadis_number,
        "arabic": arabic_text,
        "english": english_text,
        "hindi": hindi_text,
    }


def run(*args, **kwargs):
    return build_trilingual_hadis(
        collection=kwargs.get("collection", "bukhari"),
        hadis_number=kwargs.get("hadis_number", 1),
    )
