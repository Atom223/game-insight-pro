from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    # 基础配置
    APP_NAME: str = "GameInsight Pro"
    DEBUG: bool = True
    API_VERSION: str = "v1"
    
    # 服务器配置
    HOST: str = "0.0.0.0"
    PORT: int = 8888
    
    # 数据库配置
    DATABASE_URL: str = "sqlite:///./gameinsight.db"  # 开发环境使用 SQLite
    
    # Redis 配置
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # JWT 配置
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24小时
    
    # 文件上传配置
    MAX_FILE_SIZE: int = 100 * 1024 * 1024  # 100MB
    ALLOWED_EXTENSIONS: List[str] = [".png", ".jpg", ".jpeg", ".mp4", ".mov", ".gif"]
    UPLOAD_DIR: str = "./uploads"
    
    # OSS 配置（可选）
    OSS_ENDPOINT: str = ""
    OSS_ACCESS_KEY_ID: str = ""
    OSS_ACCESS_KEY_SECRET: str = ""
    OSS_BUCKET_NAME: str = ""
    
    # AI 模型配置
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4"
    OPENAI_BASE_URL: str = ""
    
    # Celery 配置
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    
    # CORS 配置
    ALLOWED_ORIGINS: List[str] = ["*"]
    
    # 分析配置
    ANALYSIS_TIMEOUT: int = 900  # 15分钟
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"  # 忽略多余的环境变量

settings = Settings()
