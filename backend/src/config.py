from pydantic_settings import BaseSettings
from typing import Optional
import os
from functools import lru_cache

class Settings(BaseSettings):
    """应用配置"""
    
    # 数据库配置
    clickhouse_host: str = os.getenv('CLICKHOUSE_HOST', 'localhost')
    clickhouse_port: int = int(os.getenv('CLICKHOUSE_PORT', '9000'))
    clickhouse_db: str = os.getenv('CLICKHOUSE_DB', 'stock_db')
    clickhouse_user: str = os.getenv('CLICKHOUSE_USER', 'default')
    clickhouse_password: str = os.getenv('CLICKHOUSE_PASSWORD', '')
    
    # 数据源配置
    data_path: str = os.getenv('DATA_PATH', './data')
    
    # AI配置
    openai_api_key: Optional[str] = os.getenv('OPENAI_API_KEY')
    openai_model: str = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
    
    # API配置
    api_host: str = os.getenv('API_HOST', '0.0.0.0')
    api_port: int = int(os.getenv('API_PORT', '8000'))
    debug: bool = os.getenv('DEBUG', 'false').lower() == 'true'
    
    # 跨域配置
    cors_origins: list = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
    # 日志配置
    log_level: str = os.getenv('LOG_LEVEL', 'INFO')
    
    class Config:
        env_file = ".env"
        case_sensitive = False

@lru_cache()
def get_settings():
    return Settings()