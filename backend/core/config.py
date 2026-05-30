from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    """应用配置类"""
    
    # 应用配置
    APP_NAME: str = "课程笔记自动整理系统"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # 数据库配置
    DATABASE_URL: str = "sqlite:///./data/database/note_sort.db"
    
    # 向量数据库配置
    LANCEDB_URI: str = "./data/vector_db"
    
    # 安全配置
    SECRET_KEY: str = "your-secret-key-here-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # AI模型配置
    # OpenAI配置
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-3.5-turbo"
    
    # 智谱AI配置
    ZHIPUAI_API_KEY: Optional[str] = None
    ZHIPUAI_MODEL: str = "chatglm3-6b"
    
    # 讯飞星火配置
    IFLYTEK_APP_ID: Optional[str] = None
    IFLYTEK_API_SECRET: Optional[str] = None
    IFLYTEK_API_KEY: Optional[str] = None
    
    # 百度文心配置
    BAIDU_APP_ID: Optional[str] = None
    BAIDU_API_KEY: Optional[str] = None
    BAIDU_SECRET_KEY: Optional[str] = None
    
    # DeepSeek配置
    DEEPSEEK_API_KEY: Optional[str] = None
    DEEPSEEK_MODEL: str = "deepseek-v4-flash"
    DEEPSEEK_PRO_MODEL: str = "deepseek-v4-pro"
    
    # OCR配置
    TESSERACT_CMD_PATH: Optional[str] = None
    TESSERACT_DATA_PREFIX: Optional[str] = None
    
    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "data/logs/app.log"
    
    # 缓存配置
    CACHE_ENABLED: bool = True
    CACHE_TTL: int = 300

    # NLP 模型路径配置
    EMBEDDING_MODEL_PATH: str = "C:\\Users\\wangp\\Desktop\\1\\all-MiniLM-L6-v2"
    BERT_MODEL_PATH: str = "C:\\Users\\wangp\\Desktop\\1\\bert-base-chinese"

    # 文件上传配置
    MAX_UPLOAD_SIZE: int = 10485760  # 100MB
    UPLOAD_DIR: str = "data/uploads"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True

settings = Settings()