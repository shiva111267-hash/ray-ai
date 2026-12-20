
import os
import uuid
from pathlib import Path
from werkzeug.utils import secure_filename

BASE_DIR = Path(__file__).resolve().parent
STORAGE_DIR = Path(
    os.getenv("RAY_STORAGE_DIR", BASE_DIR / "ray_storage")
)

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB


def initialize_storage():
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)


def save_file(file):
    if not file or not file.filename:
        raise ValueError("File is required")

    original_name = secure_filename(file.filename)

    if not original_name:
        raise ValueError("Invalid filename")

    file_id = str(uuid.uuid4())
    extension = Path(original_name).suffix[:15]

    category = Path(original_name).suffix.lower().lstrip(".")
    if not category:
        category = "other"

    folder = STORAGE_DIR / category
    folder.mkdir(parents=True, exist_ok=True)

    stored_name = file_id + extension
    destination = folder / stored_name

    size = 0

try:
    with destination.open("wb") as output:
        while True:
            chunk = file.stream.read(1024 * 1024)

            if not chunk:
                break

            size += len(chunk)

            if size > MAX_FILE_SIZE:
                raise ValueError("File exceeds 20 MB limit")

            output.write(chunk)

except Exception:
    destination.unlink(missing_ok=True)
    raise

    return {
        "file_id": file_id,
        "filename": original_name,
        "category": category,
        "size_bytes": destination.stat().st_size
    }


def get_storage_status():
    initialize_storage()

    return {
        "storage": "RAY CLOUD",
        "status": "ready",
        "local_path": str(STORAGE_DIR),
        "max_upload_bytes": MAX_FILE_SIZE
    }
