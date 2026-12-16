from home.Hadis.Long_3m_to_10m.Gdrive_Upload import upload_drive

def upload_short_video(file_path, folder_id=None, access_token=None):
    return upload_drive.upload_file(file_path=file_path, folder_id=folder_id, access_token=access_token)

def run(*args, **kwargs):
    return upload_short_video(file_path=kwargs.get("file_path") or (args[0] if args else ""), folder_id=kwargs.get("folder_id"), access_token=kwargs.get("access_token"))
