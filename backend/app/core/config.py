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
    
    # OCR Configuration (Chandra OCR only)
    OCR_ENABLED: bool = True
    OCR_ENGINE: str = os.getenv("OCR_ENGINE", "chandra")
    CHANDRA_METHOD: str = os.getenv("CHANDRA_METHOD", "hf")
    CHANDRA_PROMPT_TYPE: str = os.getenv("CHANDRA_PROMPT_TYPE", "ocr_layout")
    CHANDRA_MAX_OUTPUT_TOKENS: int = int(os.getenv("CHANDRA_MAX_OUTPUT_TOKENS", "12384"))
    CHANDRA_INCLUDE_IMAGES: bool = os.getenv("CHANDRA_INCLUDE_IMAGES", "false").lower() == "true"
    CHANDRA_INCLUDE_HEADERS_FOOTERS: bool = os.getenv("CHANDRA_INCLUDE_HEADERS_FOOTERS", "false").lower() == "true"
    CHANDRA_PAGE_RANGE: str = os.getenv("CHANDRA_PAGE_RANGE", "")
    
    # LLM Configuration (HuggingFace API)
    LLM_MODEL: str = os.getenv("LLM_MODEL", "mistralai/Mistral-7B-Instruct-v0.1")
    HUGGING_FACE_API_KEY: str = os.getenv("HUGGING_FACE_API_KEY", "")
    # Hugging Face Router / OpenAI-compatible API
    HF_TOKEN: str = os.getenv("HF_TOKEN", "")
    HF_ROUTER_BASE_URL: str = os.getenv("HF_ROUTER_BASE_URL", "https://router.huggingface.co/v1")
    HF_ROUTER_MODEL: str = os.getenv("HF_ROUTER_MODEL", "mistralai/Mistral-7B-Instruct-v0.2:featherless-ai")
    # Optional Ollama (local) configuration
    OLLAMA_URL: str = os.getenv("OLLAMA_URL", "")  # e.g., http://localhost:11434
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "mistral")
    # Optional Qwen configuration
    QWEN_API_URL: str = os.getenv("QWEN_API_URL", "")
    QWEN_API_KEY: str = os.getenv("QWEN_API_KEY", "")
    # Preferred provider order: hf_router,ollama,qwen,huggingface,regex
    LLM_PROVIDER_PRIORITY: str = os.getenv("LLM_PROVIDER_PRIORITY", "hf_router,ollama,qwen,huggingface,regex")
    
    # Legacy AI Configuration (optional fallback)
    AI_ENABLED: bool = os.getenv("AI_ENABLED", "false").lower() == "true"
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




