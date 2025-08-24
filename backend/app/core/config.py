"""
Configuration settings for the AI-Powered Hotel Concierge
"""
from typing import List, Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")
    
    # Application Settings
    APP_NAME: str = "AI-Powered Hotel Concierge"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = Field(default="development", alias="ENV")
    DEBUG: bool = Field(default=True)
    
    # API Settings
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = Field(..., description="Secret key for JWT token generation")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30)
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7)
    
    # CORS Settings
    ALLOWED_ORIGINS: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:5173"],
        description="List of allowed origins for CORS"
    )
    
    # Database Settings
    DATABASE_URL: str = Field(
        default="sqlite:///./hotel_concierge.db",
        description="Database connection URL"
    )
    DATABASE_POOL_SIZE: int = Field(default=10)
    DATABASE_MAX_OVERFLOW: int = Field(default=20)
    
    # Supabase Settings (Alternative Database)
    SUPABASE_URL: Optional[str] = Field(default=None, description="Supabase project URL")
    SUPABASE_KEY: Optional[str] = Field(default=None, description="Supabase anon key")
    
    # Vector Database Settings (ChromaDB)
    CHROMA_DB_PATH: str = Field(default="./chroma_db", description="ChromaDB storage path")
    CHROMA_COLLECTION_NAME: str = Field(default="hotel_knowledge")
    EMBEDDING_MODEL: str = Field(default="all-MiniLM-L6-v2")
    
    # AI Service Settings
    OPENAI_API_KEY: Optional[str] = Field(default=None, description="OpenAI API key")
    OPENAI_MODEL: str = Field(default="gpt-4")
    OPENAI_MAX_TOKENS: int = Field(default=1000)
    OPENAI_TEMPERATURE: float = Field(default=0.7)
    
    GEMINI_API_KEY: Optional[str] = Field(default=None, description="Google Gemini API key")
    GEMINI_MODEL: str = Field(default="gemini-pro")
    
    ANTHROPIC_API_KEY: Optional[str] = Field(default=None, description="Anthropic Claude API key")
    CLAUDE_MODEL: str = Field(default="claude-3-haiku-20240307")
    
    # New AI Provider Settings
    GROQ_API_KEY: Optional[str] = Field(default=None, description="GROQ API key")
    MISTRAL_API_KEY: Optional[str] = Field(default=None, description="Mistral API key")
    
    # Agent Service Configuration
    DEFAULT_AGENT_SUITE: str = Field(default="light", description="Default model suite: light, heavy, thinking")
    AGENT_TIMEOUT: int = Field(default=30, description="Agent response timeout in seconds")
    AGENT_MAX_RETRIES: int = Field(default=3, description="Maximum retries for agent requests")
    
    # Payment Settings (Stripe)
    STRIPE_PUBLISHABLE_KEY: Optional[str] = Field(default=None)
    STRIPE_SECRET_KEY: Optional[str] = Field(default=None)
    STRIPE_WEBHOOK_SECRET: Optional[str] = Field(default=None)
    STRIPE_CURRENCY: str = Field(default="inr")
    
    # File Storage Settings
    UPLOAD_DIR: str = Field(default="./uploads")
    MAX_FILE_SIZE: int = Field(default=50 * 1024 * 1024)  # 50MB
    ALLOWED_FILE_TYPES: List[str] = Field(
        default=[".pdf", ".docx", ".txt", ".png", ".jpg", ".jpeg"]
    )
    
    # Redis Settings (for caching and session management)
    REDIS_URL: Optional[str] = Field(default=None, description="Redis connection URL")
    CACHE_EXPIRE_TIME: int = Field(default=3600)  # 1 hour
    
    # Email Settings
    SMTP_HOST: Optional[str] = Field(default=None)
    SMTP_PORT: int = Field(default=587)
    SMTP_USERNAME: Optional[str] = Field(default=None)
    SMTP_PASSWORD: Optional[str] = Field(default=None)
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = Field(default=60)
    RATE_LIMIT_PER_HOUR: int = Field(default=1000)
    
    # Logging Settings
    LOG_LEVEL: str = Field(default="INFO")
    LOG_FILE: Optional[str] = Field(default="logs/app.log")
    
    # WebSocket Settings
    WS_MESSAGE_MAX_SIZE: int = Field(default=1024 * 1024)  # 1MB
    WS_HEARTBEAT_INTERVAL: int = Field(default=30)  # seconds
    
    # Hotel-specific Settings
    DEFAULT_TIMEZONE: str = Field(default="Asia/Kolkata")
    DEFAULT_CURRENCY: str = Field(default="INR")
    DEFAULT_LANGUAGE: str = Field(default="en")
    SUPPORTED_LANGUAGES: List[str] = Field(default=["en", "hi", "ta", "te"])
    
    # Feature Flags
    ENABLE_CHAT_LOGGING: bool = Field(default=True)
    ENABLE_ANALYTICS: bool = Field(default=True)
    ENABLE_NOTIFICATIONS: bool = Field(default=True)
    ENABLE_VOICE_MESSAGES: bool = Field(default=False)  # Future feature
    
    @property
    def database_url_sync(self) -> str:
        """Synchronous database URL for Alembic migrations"""
        if self.DATABASE_URL.startswith("sqlite"):
            return self.DATABASE_URL
        return self.DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://")


# Create settings instance
settings = Settings()