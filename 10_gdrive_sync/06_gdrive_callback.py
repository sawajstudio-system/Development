from 01_shared_core.05_callback_runner import run_callback_chain
from 10_gdrive_sync.02_gdrive_multipart_upload import upload_file_to_gdrive_folder


def upload_with_callback(file_path: str, primary_folder_id: str) -> dict:
    return run_callback_chain(
        [
            lambda: upload_file_to_gdrive_folder(file_path, primary_folder_id),
            lambda: upload_file_to_gdrive_folder(file_path, ""),
        ],
        default={"uploaded": False, "error": "Upload failed"},
    )
