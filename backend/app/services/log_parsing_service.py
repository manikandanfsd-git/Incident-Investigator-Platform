"""Reads uploaded files and parses them into LogEntry objects.

Single responsibility: file validation + delegating to the correct parser.
No merging, sorting, or critical-event detection happens here.
"""

import logging

from app.core.config import Settings
from app.core.exceptions import NoValidLogEntriesError
from app.models.log_entry import LogEntry
from app.parsers.parser_factory import ParserFactory
from app.utils.file_validation import validate_extension, validate_size

logger = logging.getLogger(__name__)


class UploadedFile:
    """Framework-agnostic representation of an uploaded file (filename + bytes)."""

    def __init__(self, filename: str, content: bytes):
        self.filename = filename
        self.content = content


class LogParsingService:
    def __init__(self, settings: Settings):
        self._settings = settings

    def parse_files(self, files: list[UploadedFile]) -> list[LogEntry]:
        all_entries: list[LogEntry] = []

        for uploaded_file in files:
            validate_extension(uploaded_file.filename)
            validate_size(
                uploaded_file.filename,
                len(uploaded_file.content),
                self._settings.max_upload_size_bytes,
            )

            text = self._decode(uploaded_file.content)
            parser = ParserFactory.get_parser(uploaded_file.filename)
            entries = parser.parse(uploaded_file.filename, text)
            logger.info("Parsed %d entries from %s", len(entries), uploaded_file.filename)
            all_entries.extend(entries)

        if not all_entries:
            raise NoValidLogEntriesError()

        return all_entries

    @staticmethod
    def _decode(content: bytes) -> str:
        for encoding in ("utf-8", "utf-8-sig", "latin-1"):
            try:
                return content.decode(encoding)
            except UnicodeDecodeError:
                continue
        return content.decode("utf-8", errors="replace")
