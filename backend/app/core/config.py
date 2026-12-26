# env vars, settings

import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import model_validator

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    DATABASE_URL: str = ""
    SECRET_KEY: str = ""
    REFRESH_SECRET_KEY: str = ""
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30  # 30 minutes (short-lived)
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 10080  # 7 days
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]
    COOKIE_SECURE: bool = False  # Set True in production (HTTPS)
    COOKIE_SAMESITE: str = "lax"  # Set "none" if frontend and backend are on different domains (with COOKIE_SECURE=True)
    COOKIE_DOMAIN: str | None = None
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = ""
    SMTP_FROM_NAME: str = "BloodCoord"
    SMTP_USE_TLS: bool = True
    SMTP_USE_SSL: bool = False
    BREVO_API_KEY: str = ""
    RESEND_API_KEY: str = ""
    EMAIL_LOG_TO_TERMINAL: bool = True
    UPSTASH_REDIS_REST_URL: str = ""
    UPSTASH_REDIS_REST_TOKEN: str = ""

    model_config = SettingsConfigDict(
        env_file=(BASE_DIR / ".env", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @model_validator(mode="after")
    def _validate_required_settings(self) -> "Settings":
        errors = []
        if not self.DATABASE_URL:
            errors.append("DATABASE_URL is required")
        if not self.SECRET_KEY:
            errors.append("SECRET_KEY is required")
        if not self.REFRESH_SECRET_KEY:
            errors.append("REFRESH_SECRET_KEY is required — use a different value than SECRET_KEY")
        if errors:
            raise ValueError("; ".join(errors))
        if self.DATABASE_URL.startswith("postgres://"):
            self.DATABASE_URL = self.DATABASE_URL.replace("postgres://", "postgresql://", 1)
        if self.ACCESS_TOKEN_EXPIRE_MINUTES < 30:
            self.ACCESS_TOKEN_EXPIRE_MINUTES = 30
        return self


settings = Settings()
