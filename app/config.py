"""Configuration, read only from environment variables."""
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    port: int
    app_version: str
    git_sha: str
    log_level: str
    startup_delay_seconds: float


def load_settings() -> Settings:
    return Settings(
        port=int(os.getenv("PORT", "8000")),
        app_version=os.getenv("APP_VERSION", "dev"),
        git_sha=os.getenv("GIT_SHA", "unknown"),
        log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
        startup_delay_seconds=float(os.getenv("STARTUP_DELAY_SECONDS", "0")),
    )
