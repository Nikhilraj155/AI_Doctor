import os
import uuid
import aiofiles
from pathlib import Path

from app.core.config import settings


def get_file_extension(filename: str) -> str:
    """Extract file extension from filename."""
    if "." in filename:
        return filename.rsplit(".", 1)[1].lower()
    return ""


async def save_uploaded_file(contents: bytes, filename: str, user_id: str) -> str:
    """Save uploaded file to disk."""
    # Create upload directory if not exists
    upload_dir = Path(settings.UPLOAD_DIR) / user_id
    upload_dir.mkdir(parents=True, exist_ok=True)

    # Generate unique filename
    extension = get_file_extension(filename)
    unique_filename = f"{uuid.uuid4()}.{extension}"
    file_path = upload_dir / unique_filename

    # Save file
    async with aiofiles.open(file_path, "wb") as f:
        await f.write(contents)

    return str(file_path)


async def read_file(file_path: str) -> bytes:
    """Read file from disk."""
    async with aiofiles.open(file_path, "rb") as f:
        return await f.read()


def delete_file(file_path: str) -> bool:
    """Delete file from disk."""
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
        return False
    except Exception:
        return False
