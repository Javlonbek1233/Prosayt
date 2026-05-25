import os
from pathlib import Path
from pydantic import BaseSettings, AnyUrl, validator

BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    PROJECT_NAME: str = "Ocean Nexus"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "supersecretkey123")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 1440
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@db:5432/oceannexus")
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://redis:6379/0")
    EMAIL_FROM: str = os.getenv("EMAIL_FROM", "no-reply@oceannexus.io")
    SMTP_HOST: str = os.getenv("SMTP_HOST", "smtp.example.com")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", 587))
    SMTP_USER: str = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "")
    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:8000")
    CORS_ORIGINS: list[str] = ["*"]
    ADMIN_EMAILS: list[str] = ["admin@oceannexus.io"]
    RATE_LIMIT: int = 100

    class Config:
        env_file = BASE_DIR / ".env"

    @validator("CORS_ORIGINS", pre=True)
    def assemble_cors_origins(cls, v):
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

settings = Settings()
