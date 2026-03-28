"""应用配置模块，从 .env 文件读取环境变量。"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用全局配置。"""

    DATABASE_URL: str = "sqlite:///./blog.db"
    # 无默认值：强制必须在 .env 中设置，缺失时启动即报错
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
