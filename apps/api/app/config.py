"""
Configurações da aplicação
"""
import os
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Configurações gerais
    app_name: str = "Meta Ads Analytics API"
    version: str = "1.0.0"
    debug: bool = False
    
    # Banco de dados
    database_url: str = "postgresql://postgres:password@localhost:5432/meta_ads_analytics"
    redis_url: Optional[str] = "redis://localhost:6379"
    
    # Meta Ads API
    meta_app_id: Optional[str] = None
    meta_app_secret: Optional[str] = None
    meta_webhook_verify_token: Optional[str] = None
    
    # Configurações de ingestão
    ingestion_schedule_cron: str = "*/180 * * * *"  # A cada 3 horas
    encryption_key: str = "your-32-byte-encryption-key-here"
    
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_workers: int = 1
    
    # Logging
    log_level: str = "INFO"
    
    # CORS
    cors_origins: list = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Instância global das configurações
settings = Settings()
