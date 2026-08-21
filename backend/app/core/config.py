import os
from typing import List
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Workstation Manager"
    API_V1_STR: str = "/api/v1"
    VERSION: str = "1.0.0"
    
    # Secret Key for JWT
    SECRET_KEY: str = os.getenv("SECRET_KEY", "wm-super-secure-jwt-secret-key-change-in-production-2026")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1 day
    
    # Credential Encryption Key (Fernet 32-byte urlsafe base64)
    # Default is provided for quick startup, replace in production
    CREDENTIALS_ENCRYPTION_KEY: str = os.getenv(
        "CREDENTIALS_ENCRYPTION_KEY", 
        "1Z6nQ_i4gB8P3oVd7yU8W2mX0cL5eK9tJ3rA6sD1fG4="
    )
    
    # Database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        "sqlite+aiosqlite:///./workstation_manager.db"
    )
    
    # Redis
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8080",
        "http://127.0.0.1:8080",
        "*"
    ]
    
    # Telegram Bot
    TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    TELEGRAM_ENABLED: bool = os.getenv("TELEGRAM_ENABLED", "false").lower() == "true"
    
    # Server Public URL for Agent downloads
    SERVER_PUBLIC_URL: str = os.getenv("SERVER_PUBLIC_URL", "http://127.0.0.1:8000")
    
    # Metrics Retention (Days)
    METRICS_RETENTION_DAYS: int = 30
    AUDIT_RETENTION_DAYS: int = 365
    
    class Config:
        case_sensitive = True
        env_file = ".env"

settings = Settings()
