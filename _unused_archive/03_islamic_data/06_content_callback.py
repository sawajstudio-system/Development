from 01_shared_core.05_callback_runner import run_callback_chain
from 03_islamic_data.01_fawaz_hadith import fetch_fawaz_hadith
from 03_islamic_data.02_quran_qf_fetcher import fetch_qf_verse
from 03_islamic_data.03_quran_cloud_fetcher import fetch_quran_cloud_ayah
from 03_islamic_data.04_ummah_fetcher import fetch_ummah_content


def fetch_next_content() -> dict:
    fallback = {
        "id": "fallback_1",
        "reference": "Sahih al-Bukhari",
        "arabic": "إِنَّمَا الأَعْمَالُ بِالنِّيَّاتِ",
        "english": "The reward of deeds depends upon the intentions.",
    }
    return run_callback_chain(
        [fetch_fawaz_hadith, fetch_quran_cloud_ayah, fetch_qf_verse, fetch_ummah_content],
        default=fallback,
    )
