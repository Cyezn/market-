# core/config.py
from pydantic import BaseModel, Field, AnyUrl, field_validator as validator
from typing import Optional
from pathlib import Path
import secrets
import os

class Settings(BaseModel):
    # App
    ENVIRONMENT: str = Field("development", env="ENVIRONMENT")
    APP_NAME: str = Field("marketsquare", env="APP_NAME")
    APP_HOST: str = Field("0.0.0.0", env="APP_HOST")
    APP_PORT: int = Field(8000, env="APP_PORT")

    # Database
    DB_HOST: str = Field(..., env="DB_HOST")
    DB_PORT: int = Field(5432, env="DB_PORT")
    DB_NAME: str = Field(..., env="DB_NAME")
    DB_USER: str = Field(..., env="DB_USER")
    DB_PASSWORD: str = Field(..., env="DB_PASSWORD")
    DATABASE_URL: Optional[str] = Field(None, env="DATABASE_URL")

    # JWT
    JWT_SECRET: str = Field(..., env="JWT_SECRET")
    JWT_ALGORITHM: str = Field("HS256", env="JWT_ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(60, env="ACCESS_TOKEN_EXPIRE_MINUTES")

    # Uploads
    UPLOAD_DIR: Path = Field(Path("/images"), env="UPLOAD_DIR")
    MAX_UPLOAD_SIZE_MB: int = Field(10, env="MAX_UPLOAD_SIZE_MB")
    MEDIA_BASE_URL: Optional[AnyUrl] = Field(None, env="MEDIA_BASE_URL")

    # SMTP
    SMTP_HOST: Optional[str] = Field(None, env="SMTP_HOST")
    SMTP_PORT: Optional[int] = Field(None, env="SMTP_PORT")
    SMTP_USER: Optional[str] = Field(None, env="SMTP_USER")
    SMTP_PASSWORD: Optional[str] = Field(None, env="SMTP_PASSWORD")
    SMTP_FROM: Optional[str] = Field(None, env="SMTP_FROM")

    # Payment
    PAYSTACK_SECRET_KEY: Optional[str] = Field(None, env="PAYSTACK_SECRET_KEY")
    STRIPE_SECRET_KEY: Optional[str] = Field(None, env="STRIPE_SECRET_KEY")

    # Logging
    LOG_LEVEL: str = Field("info", env="LOG_LEVEL")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    # Derived settings / validators
    @validator("DATABASE_URL", pre=True, always=True)
    def assemble_db_connection(cls, v, values):
        if v:
            return v
        host = values.get("DB_HOST")
        port = values.get("DB_PORT")
        name = values.get("DB_NAME")
        user = values.get("DB_USER")
        password = values.get("DB_PASSWORD")
        return f"postgresql://{user}:{password}@{host}:{port}/{name}"

    @validator("JWT_SECRET", pre=True, always=True)
    def ensure_jwt_secret(cls, v):
        if v and len(v) >= 32:
            return v
        # generate a random 48-byte hex secret if not provided or too short
        return secrets.token_hex(48)

    @validator("UPLOAD_DIR", pre=True, always=True)
    def normalize_upload_dir(cls, v):
        # Accept string or Path, convert to Path
        p = Path(v)
        return p

    def create_upload_dir_if_missing(self):
        """
        Create upload directory if it doesn't exist.
        In production with external mounts, the directory should exist on host and be mounted.
        """
        try:
            self.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
            # Ensure writable
            testfile = self.UPLOAD_DIR / ".writable_test"
            with open(testfile, "w") as f:
                f.write("ok")
            testfile.unlink()
        except Exception as exc:
            # Warn but do not crash here; a permission error in production means directory should be prepared on host.
            print(f"[WARN] Could not create or write to UPLOAD_DIR '{self.UPLOAD_DIR}': {exc}")

# Single settings instance to import elsewhere
settings = Settings()
# Attempt to create upload dir on application start (safe no-op if mounted read-only)
settings.create_upload_dir_if_missing()
