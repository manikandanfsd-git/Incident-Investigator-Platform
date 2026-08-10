"""Application settings, loaded from environment variables / .env file."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.constants import DEFAULT_OPENROUTER_MODEL


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # OpenRouter
    openrouter_api_key: str = ""
    openrouter_model: str = DEFAULT_OPENROUTER_MODEL
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_timeout_seconds: int = 120
    openrouter_max_retries: int = 3

    # Server
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    backend_cors_origins: str = "http://localhost:3000"
    log_level: str = "INFO"

    # Uploads
    max_upload_size_mb: int = 10
    max_files_per_request: int = 10

    # Abuse protection
    rate_limit_max_requests: int = 10
    rate_limit_window_seconds: float = 600.0
    max_request_body_size_mb: int = 120

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.backend_cors_origins.split(",") if origin.strip()]

    @property
    def max_upload_size_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024

    @property
    def max_request_body_size_bytes(self) -> int:
        return self.max_request_body_size_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
