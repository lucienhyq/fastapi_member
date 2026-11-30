from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """全局环境配置（自动从根目录 .env 读取）"""

    APP_TITLE: str = "FastAPI 会员管理系统"
    APP_VERSION: str = "1.0.0"

    DATABASE_URL: str = "sqlite:///./fastapi.db"

    JWT_SECRET_KEY: str = "b7f8c2a9e4d1603f8a5c9e2b4d7f1a3c8e6d4b2a9f0c5e7d3b1a8c6e4f2d0a9b"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 120

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
