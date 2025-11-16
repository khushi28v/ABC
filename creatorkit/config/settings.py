"""Application settings and configuration"""

import os
from pathlib import Path
from typing import Optional
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseModel):
    """Application settings"""
    
    # LLM Configuration
    llm_provider: str = Field(default="mock", description="LLM provider (mock, openai, anthropic)")
    openai_api_key: Optional[str] = Field(default=None, description="OpenAI API key")
    
    # Agent Configuration
    max_retries: int = Field(default=3, description="Maximum retries for agent operations")
    timeout_seconds: int = Field(default=30, description="Timeout for agent operations")
    
    # Observability
    log_level: str = Field(default="INFO", description="Logging level")
    enable_metrics: bool = Field(default=True, description="Enable metrics collection")
    
    # Paths
    base_dir: Path = Field(default_factory=lambda: Path.home() / ".creatorkit")
    memory_dir: Path = Field(default_factory=lambda: Path.home() / ".creatorkit" / "memory")
    logs_dir: Path = Field(default_factory=lambda: Path.home() / ".creatorkit" / "logs")
    
    class Config:
        env_prefix = ""
        case_sensitive = False
    
    def __init__(self, **data):
        super().__init__(**data)
        # Override from environment variables
        self.llm_provider = os.getenv("LLM_PROVIDER", self.llm_provider)
        self.openai_api_key = os.getenv("OPENAI_API_KEY", self.openai_api_key)
        self.max_retries = int(os.getenv("MAX_RETRIES", str(self.max_retries)))
        self.timeout_seconds = int(os.getenv("TIMEOUT_SECONDS", str(self.timeout_seconds)))
        self.log_level = os.getenv("LOG_LEVEL", self.log_level)
        self.enable_metrics = os.getenv("ENABLE_METRICS", "true").lower() == "true"
        
        # Create directories
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)


_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get application settings singleton"""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
