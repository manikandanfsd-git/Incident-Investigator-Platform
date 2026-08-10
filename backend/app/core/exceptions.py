"""Application-specific exception types.

Each maps to a friendly HTTP response in app.api.routes.investigate's
exception handlers, keeping error-shaping logic out of the services.
"""


class IIPError(Exception):
    """Base class for all application-raised errors."""


class UnsupportedFileTypeError(IIPError):
    def __init__(self, filename: str, allowed: set[str]):
        self.filename = filename
        self.allowed = allowed
        super().__init__(
            f"Unsupported file type for '{filename}'. Allowed extensions: {sorted(allowed)}"
        )


class FileTooLargeError(IIPError):
    def __init__(self, filename: str, size_bytes: int, max_bytes: int):
        self.filename = filename
        self.size_bytes = size_bytes
        self.max_bytes = max_bytes
        super().__init__(
            f"File '{filename}' is {size_bytes} bytes, exceeding the {max_bytes} byte limit."
        )


class NoValidLogEntriesError(IIPError):
    def __init__(self):
        super().__init__(
            "No valid log entries could be parsed from the uploaded files."
        )


class InvalidIncidentMetadataError(IIPError):
    """Raised when incident title/description fail server-side validation."""


class TooManyFilesError(IIPError):
    def __init__(self, file_count: int, max_files: int):
        self.file_count = file_count
        self.max_files = max_files
        super().__init__(f"Received {file_count} files, exceeding the {max_files} file limit.")


class RateLimitExceededError(IIPError):
    def __init__(self, max_requests: int, window_seconds: float):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        super().__init__(
            f"Rate limit exceeded: max {max_requests} requests per {int(window_seconds)}s. Try again shortly."
        )


class RequestTooLargeError(IIPError):
    def __init__(self, content_length_bytes: int, max_bytes: int):
        self.content_length_bytes = content_length_bytes
        self.max_bytes = max_bytes
        super().__init__(
            f"Request body is {content_length_bytes} bytes, exceeding the {max_bytes} byte limit."
        )


class AIClientError(IIPError):
    """Raised when the upstream AI provider fails after retries."""


class AITimeoutError(AIClientError):
    pass


class AIMalformedResponseError(AIClientError):
    """Raised when the AI response is not valid JSON matching the schema."""
