from 01_shared_core.01_env_secret_loader import get_secret
from 10_gdrive_sync.02_gdrive_multipart_upload import upload_file_to_gdrive_folder


def upload_story_video(file_path: str) -> dict:
    return upload_file_to_gdrive_folder(file_path, get_secret("GDRIVE_F_STORY_ID"))
