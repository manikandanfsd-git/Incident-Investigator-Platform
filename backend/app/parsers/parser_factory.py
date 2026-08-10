"""Selects the right LogParser for a given filename.

Adding support for a new extension means adding one entry here —
no existing parser implementation needs to change.
"""

from pathlib import Path

from app.core.exceptions import UnsupportedFileTypeError
from app.parsers.base import LogParser
from app.parsers.json_log_parser import JsonLogParser
from app.parsers.text_log_parser import TextLogParser


class ParserFactory:
    _EXTENSION_MAP: dict[str, type[LogParser]] = {
        ".log": TextLogParser,
        ".txt": TextLogParser,
        ".json": JsonLogParser,
    }

    @classmethod
    def get_parser(cls, filename: str) -> LogParser:
        extension = Path(filename).suffix.lower()
        parser_cls = cls._EXTENSION_MAP.get(extension)
        if parser_cls is None:
            raise UnsupportedFileTypeError(filename, set(cls._EXTENSION_MAP.keys()))
        return parser_cls()
