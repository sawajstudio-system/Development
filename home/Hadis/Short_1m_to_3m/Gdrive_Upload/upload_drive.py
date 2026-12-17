"""Hadis Short Gdrive Upload wrapper."""
from home.Hadis.Long_3m_to_10m.Gdrive_Upload import upload_drive


def run(*args, **kwargs):
    return upload_drive.run(*args, **kwargs)
