"""Parser interface. New file formats are supported by adding a new
implementation and registering it in ParserFactory — existing parsers
never need to change (Open/Closed Principle).
"""

from abc import ABC, abstractmethod

from app.models.log_entry import LogEntry


class LogParser(ABC):
    """Reads raw file content and returns normalized LogEntry objects.

    Implementations must never call an AI model — parsing is deterministic.
    """

    @abstractmethod
    def parse(self, filename: str, content: str) -> list[LogEntry]:
        """Parse raw file content into a list of LogEntry objects."""
        raise NotImplementedError
