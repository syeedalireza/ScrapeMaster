"""
Application configuration management
"""

from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Application
    APP_NAME: str = "ScrapeMaster"
    APP_ENV: str = "development"
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"
    
    # API
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_SECRET_KEY: str = "change-this-in-production-minimum-32-characters-long"
    API_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # PostgreSQL
    POSTGRES_HOST: str = "postgres"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "scrapemaster"
    POSTGRES_USER: str = "scrapemaster"
    POSTGRES_PASSWORD: str = "postgres"
    
    # MongoDB
    MONGO_HOST: str = "mongodb"
    MONGO_PORT: int = 27017
    MONGO_DB: str = "scrapemaster"
    MONGO_USER: str = "scrapemaster"
    MONGO_PASSWORD: str = "mongo"
    
    # Redis
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: str = "redis"
    REDIS_DB: int = 0
    
    # Celery
    CELERY_BROKER_URL: str = "redis://:redis@redis:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://:redis@redis:6379/0"
    
    # Scraping
    DEFAULT_RATE_LIMIT: int = 2
    MAX_CONCURRENT_REQUESTS: int = 16
    DOWNLOAD_DELAY: int = 1
    RESPECT_ROBOTS_TXT: bool = True
    USER_AGENT_ROTATION: bool = True
    
    # Proxy
    PROXY_ENABLED: bool = False
    PROXY_ROTATION_ENABLED: bool = False
    
    # CAPTCHA
    CAPTCHA_SOLVER_ENABLED: bool = False
    CAPTCHA_API_KEY: str = ""
    
    # ML
    ML_ENABLED: bool = True
    ML_MODEL_PATH: str = "ml/models/"
    ML_CONFIDENCE_THRESHOLD: float = 0.75
    
    # Security
    CORS_ORIGINS: List[str] = ["http://localhost", "http://localhost:80"]
    ALLOWED_HOSTS: List[str] = ["localhost", "127.0.0.1"]
    
    @property
    def postgres_url(self) -> str:
        """PostgreSQL connection URL"""
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
    
    @property
    def postgres_async_url(self) -> str:
        """PostgreSQL async connection URL"""
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
    
    @property
    def mongo_url(self) -> str:
        """MongoDB connection URL"""
        return f"mongodb://{self.MONGO_USER}:{self.MONGO_PASSWORD}@{self.MONGO_HOST}:{self.MONGO_PORT}"
    
    @property
    def redis_url(self) -> str:
        """Redis connection URL"""
        return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
