import os
from typing import List
from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # API Configuration
    API_TITLE: str = "VectraMind API"
    API_VERSION: str = "1.0.0"
    
    # CORS Configuration
    CORS_ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]
    
    # OpenAI Configuration
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4-turbo")
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
    
    # OpenRouter Configuration (Alternative LLM Provider)
    OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", "")
    OPENROUTER_MODEL: str = os.getenv("OPENROUTER_MODEL", "openai/gpt-4-turbo")
    
    # Google Gemini Configuration
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-pro")
    
    # LLM Provider Selection (openai, openrouter, gemini)
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "openrouter")
    
    # Database Configuration
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "sqlite:///./data/vectramind.db"
    )
    
    # Vector Store Configuration
    VECTOR_DB_TYPE: str = os.getenv("VECTOR_DB_TYPE", "chromadb")
    PERSIST_DIRECTORY: str = os.getenv("PERSIST_DIRECTORY", "./data/chroma")
    
    # File Upload Configuration
    MAX_FILE_SIZE: int = int(os.getenv("MAX_FILE_SIZE", 50000000))  # 50MB
    ALLOWED_EXTENSIONS: List[str] = os.getenv("ALLOWED_EXTENSIONS", "pdf").split(",")
    UPLOAD_DIRECTORY: str = os.getenv("UPLOAD_DIRECTORY", "./data/uploads")
    
    # RAG Configuration
    TOP_K_CHUNKS: int = int(os.getenv("TOP_K_CHUNKS", 5))
    CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", 1024))
    CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", 256))
    MIN_RELEVANCE_SCORE: float = float(os.getenv("MIN_RELEVANCE_SCORE", 0.3))
    
    # LLM Configuration
    LLM_TEMPERATURE: float = 0.3  # Low temperature for factuality
    LLM_MAX_TOKENS: int = 1024
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Create settings instance
settings = Settings()

# Ensure required directories exist
Path(settings.UPLOAD_DIRECTORY).mkdir(parents=True, exist_ok=True)
Path(settings.PERSIST_DIRECTORY).mkdir(parents=True, exist_ok=True)
Path("./data").mkdir(parents=True, exist_ok=True)
