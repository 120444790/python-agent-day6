from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Python Agent Day5"
    DEBUG: bool = True

    DATABASE_URL: str
    REDIS_URL: str
    REDIS_TTL: int = 86400

    AMD_API_KEY: str = ""
    AMD_BASE_URL: str = "https://developer.amd.com.cn/radeon/v1"
    AMD_MODEL: str = "Gemma-4-31B-IT"
    AMD_CHAT_COMPLETIONS_PATH: str = "/chat/completions"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()