from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = ""
    DB_NAME: str = "swaplens"

    # JWT
    JWT_SECRET_KEY: str = "swaplens-dev-secret-key-2024"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRY_HOURS: int = 24

    # API Keys
    ONEINCH_API_KEY: Optional[str] = None
    COINGECKO_API_KEY: Optional[str] = None
    ODOS_API_KEY: Optional[str] = None
    COWSWAP_API_KEY: Optional[str] = None

    # Scheduler
    INGESTION_INTERVAL_SECONDS: int = 30
    STALE_THRESHOLD_SECONDS: int = 60

    # App
    APP_ENV: str = "development"
    LOG_LEVEL: str = "INFO"
    CORS_ORIGINS: str = "http://localhost:5173"

    @property
    def DATABASE_URL(self) -> str:
        return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?charset=utf8mb4"

    @property
    def ASYNC_DATABASE_URL(self) -> str:
        return f"mysql+aiomysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?charset=utf8mb4"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
