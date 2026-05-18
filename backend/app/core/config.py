"""Configuration settings for OperaiQ backend"""

from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    """Application settings"""

    # API Configuration
    API_TITLE: str = "OperaiQ API"
    API_VERSION: str = "0.1.0"
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./operaiq.db")
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://localhost:8080",
    ]
    ALLOWED_HOSTS: List[str] = ["localhost", "127.0.0.1", "*"]
    
    # File Upload
    MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024  # 50MB
    UPLOAD_DIR: str = "uploads"
    ALLOWED_FILE_TYPES: List[str] = [".pdf", ".png", ".jpg", ".jpeg", ".gif"]
    
    # OCR Configuration
    OCR_ENABLED: bool = True
    OCR_ENGINE: str = os.getenv("OCR_ENGINE", "tesseract")  # paddleocr or tesseract
    
    # AI Configuration
    AI_ENABLED: bool = True
    AI_MODEL: str = os.getenv("AI_MODEL", "gemini-pro")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    
    # Processing
    CONFIDENCE_THRESHOLD: float = 0.6
    PROCESSING_TIMEOUT: int = 300  # 5 minutes
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
