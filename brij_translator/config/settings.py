"""Configuration settings for Brij Language Translator."""

import os
from typing import List, Optional, Dict, Any
from pathlib import Path
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


class DatabaseConfig(BaseModel):
    """Database configuration."""
    url: str = Field(default="sqlite:///brij_translator.db", description="Database URL")
    echo: bool = Field(default=False, description="Enable SQL logging")
    pool_size: int = Field(default=5, description="Connection pool size")
    max_overflow: int = Field(default=10, description="Max overflow connections")


class AudioConfig(BaseModel):
    """Audio processing configuration."""
    sample_rate: int = Field(default=22050, description="Audio sample rate")
    audio_format: str = Field(default="wav", description="Default audio format")
    max_duration: int = Field(default=30, description="Max audio duration in seconds")
    quality: str = Field(default="medium", description="Audio quality")
    storage_path: str = Field(default="audio/", description="Audio storage path")


class CacheConfig(BaseModel):
    """Offline cache configuration."""
    enabled: bool = Field(default=True, description="Enable offline caching")
    cache_size_mb: int = Field(default=100, description="Cache size in MB")
    essential_terms_count: int = Field(default=1000, description="Number of essential terms to cache")
    cache_duration_hours: int = Field(default=24, description="Cache duration in hours")
    cache_path: str = Field(default="cache/", description="Cache storage path")


class ContextFileConfig(BaseModel):
    """Context file configuration."""
    context_files_path: str = Field(default="data/", description="Path to context files")
    primary_context_file: str = Field(default="product.md", description="Primary context file")
    auto_reload: bool = Field(default=True, description="Auto-reload context files")
    reload_interval_minutes: int = Field(default=60, description="Reload interval in minutes")
    confidence_threshold: float = Field(default=0.7, description="Minimum confidence for context extraction")


class APIConfig(BaseModel):
    """API configuration."""
    host: str = Field(default="0.0.0.0", description="API host")
    port: int = Field(default=8000, description="API port")
    debug: bool = Field(default=False, description="Debug mode")
    cors_origins: List[str] = Field(default=["*"], description="CORS allowed origins")
    rate_limit_per_minute: int = Field(default=100, description="Rate limit per minute")


class TranslationConfig(BaseModel):
    """Translation system configuration."""
    default_confidence_threshold: float = Field(default=0.5, description="Default confidence threshold")
    max_alternatives: int = Field(default=5, description="Maximum alternative translations")
    enable_sentiment_analysis: bool = Field(default=True, description="Enable sentiment analysis")
    enable_cultural_context: bool = Field(default=True, description="Enable cultural context")
    unknown_term_threshold: int = Field(default=3, description="Threshold for flagging unknown terms")


class CommunityConfig(BaseModel):
    """Community contribution configuration."""
    enable_contributions: bool = Field(default=True, description="Enable community contributions")
    auto_approve_verified_users: bool = Field(default=False, description="Auto-approve verified users")
    moderation_queue_size: int = Field(default=100, description="Moderation queue size")
    contribution_rate_limit: int = Field(default=10, description="Contributions per user per day")


class Settings(BaseSettings):
    """Main application settings."""
    
    # Environment
    environment: str = Field(default="development", description="Environment (development/production)")
    debug: bool = Field(default=True, description="Debug mode")
    log_level: str = Field(default="INFO", description="Logging level")
    
    # Component configurations
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    audio: AudioConfig = Field(default_factory=AudioConfig)
    cache: CacheConfig = Field(default_factory=CacheConfig)
    context_files: ContextFileConfig = Field(default_factory=ContextFileConfig)
    api: APIConfig = Field(default_factory=APIConfig)
    translation: TranslationConfig = Field(default_factory=TranslationConfig)
    community: CommunityConfig = Field(default_factory=CommunityConfig)
    
    # Paths
    base_path: Path = Field(default_factory=lambda: Path.cwd())
    data_path: Path = Field(default_factory=lambda: Path.cwd() / "data")
    logs_path: Path = Field(default_factory=lambda: Path.cwd() / "logs")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        env_nested_delimiter = "__"
        case_sensitive = False
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._ensure_directories()
    
    def _ensure_directories(self) -> None:
        """Ensure required directories exist."""
        directories = [
            self.data_path,
            self.logs_path,
            self.base_path / self.audio.storage_path,
            self.base_path / self.cache.cache_path,
            self.base_path / self.context_files.context_files_path,
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    def get_context_file_path(self, filename: Optional[str] = None) -> Path:
        """Get path to context file."""
        filename = filename or self.context_files.primary_context_file
        return self.base_path / self.context_files.context_files_path / filename
    
    def get_database_url(self) -> str:
        """Get database URL with proper path resolution."""
        if self.database.url.startswith("sqlite:///"):
            db_path = self.database.url.replace("sqlite:///", "")
            if not os.path.isabs(db_path):
                db_path = self.base_path / db_path
            return f"sqlite:///{db_path}"
        return self.database.url
    
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.environment.lower() == "production"
    
    def get_audio_storage_path(self) -> Path:
        """Get audio storage path."""
        return self.base_path / self.audio.storage_path
    
    def get_cache_path(self) -> Path:
        """Get cache storage path."""
        return self.base_path / self.cache.cache_path


# Global settings instance
settings = Settings()