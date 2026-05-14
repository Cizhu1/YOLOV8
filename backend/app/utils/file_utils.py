import os
import uuid
from werkzeug.utils import secure_filename

IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'webp'}
VIDEO_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv'}
ALLOWED_EXTENSIONS = IMAGE_EXTENSIONS | VIDEO_EXTENSIONS


def get_extension(filename: str) -> str:
    return filename.rsplit('.', 1)[1].lower() if '.' in filename else ''


def allowed_file(filename: str) -> bool:
    return get_extension(filename) in ALLOWED_EXTENSIONS


def is_image(filename: str) -> bool:
    return get_extension(filename) in IMAGE_EXTENSIONS


def is_video(filename: str) -> bool:
    return get_extension(filename) in VIDEO_EXTENSIONS


def save_upload_file(file_storage, save_dir: str):
    original_name = file_storage.filename
    ext = get_extension(original_name)
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    safe_name = secure_filename(unique_name)
    full_path = os.path.join(save_dir, safe_name)
    os.makedirs(save_dir, exist_ok=True)
    file_storage.save(full_path)
    return original_name, safe_name, full_path, ext
