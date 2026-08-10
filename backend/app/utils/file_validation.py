"""Upload validation helpers — extension and size checks only."""

from pathlib import Path

from app.core.constants import SUPPORTED_FILE_EXTENSIONS
from app.core.exceptions import FileTooLargeError, UnsupportedFileTypeError


def validate_extension(filename: str) -> None:
    extension = Path(filename).suffix.lower()
    if extension not in SUPPORTED_FILE_EXTENSIONS:
        raise UnsupportedFileTypeError(filename, SUPPORTED_FILE_EXTENSIONS)


def validate_size(filename: str, size_bytes: int, max_bytes: int) -> None:
    if size_bytes > max_bytes:
        raise FileTooLargeError(filename, size_bytes, max_bytes)


def derive_service_name(filename: str) -> str:
    """Fallback service name derived from the uploaded filename."""
    stem = Path(filename).stem
    return stem.replace("_", "-").replace(" ", "-").lower()
