from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "sqlite:///./dex_aggregator.db"
    ASYNC_DATABASE_URL: str = "sqlite+aiosqlite:///./dex_aggregator.db"

    # JWT
    JWT_SECRET_KEY: str = "dex-aggregator-crypto-secret-2026"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRY_HOURS: int = 24

    # Scheduler
    RATE_FETCH_INTERVAL_SECONDS: int = 30

    # App
    APP_ENV: str = "development"
    LOG_LEVEL: str = "INFO"
    CORS_ORIGINS: str = "http://localhost:5173"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
