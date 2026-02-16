"""
Application configuration settings
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    APP_NAME: str = "SAR Narrative Generator"
    VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Database
    DATABASE_URL: str = "mysql+pymysql://root:kali@localhost:3306/sar_db"
    
    # CORS
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:3001"]
    
    # File Upload
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: list = [".csv"]
    
    # Suspicious Activity Detection Thresholds
    HIGH_VALUE_THRESHOLD: float = 10000.0
    VELOCITY_TIME_WINDOW_HOURS: int = 24
    VELOCITY_COUNT_THRESHOLD: int = 5
    STRUCTURED_AMOUNT_TOLERANCE: float = 100.0
    
    # High-risk recipients (for demo purposes)
    HIGH_RISK_RECIPIENTS: list = ["Offshore Corp", "Cash Exchange LLC", "Unknown Entity"]
    
    # LLM Configuration
    LLM_PROVIDER: str = "openai"  # Options: "openai", "bedrock", "local"
    LLM_MODEL: str = "gpt-3.5-turbo"  # Default model
    LLM_TEMPERATURE: float = 0.3  # Low temp for consistency
    LLM_MAX_TOKENS: int = 2000
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_API_BASE: Optional[str] = None  # For local LLMs with OpenAI-compatible API
    
    # AWS Bedrock Configuration (if using)
    AWS_REGION: str = "us-east-1"
    BEDROCK_MODEL_ID: str = "anthropic.claude-v2"
    
    # Local LLM Configuration (if using)
    LOCAL_MODEL_PATH: Optional[str] = None
    
    # RAG Configuration
    ENABLE_RAG: bool = False  # Enable retrieval-augmented generation
    VECTOR_DB_PATH: str = "./data/vector_db"
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    RAG_TOP_K: int = 5  # Number of similar cases to retrieve
    
    # Reasoning Trace Configuration
    ENABLE_REASONING_TRACE: bool = True
    SAVE_LLM_PROMPTS: bool = True  # Store prompts for audit
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
