from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "AI Content Pipeline API"
    app_version: str = "0.1.0"
    api_v1_prefix: str = "/api/v1"
    cors_origins: list[str] = Field(default=["http://localhost:5173"])

    database_url: str = "postgresql+psycopg://user:password@db:5432/content_pipeline"

    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-chat"
    qwen_api_key: str = ""
    qwen_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    qwen_model: str = "qwen-plus"
    openrouter_api_key: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_model: str = "openrouter/auto"
    openrouter_site_url: str = ""
    openrouter_site_name: str = "AI Content Pipeline"

    llm_timeout_seconds: float = 45.0
    uploads_dir: str = "uploads"

    jimeng_access_key: str = ""
    jimeng_secret_key: str = ""
    jimeng_base_url: str = "https://visual.volcengineapi.com"
    jimeng_region: str = "cn-north-1"
    jimeng_service: str = "cv"
    jimeng_submit_action_image: str = ""
    jimeng_submit_action_video: str = ""
    jimeng_query_action: str = ""
    jimeng_action_version: str = ""
    jimeng_image_req_key: str = ""
    jimeng_video_req_key: str = ""
    jimeng_timeout_seconds: float = 90.0


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
