from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional, List


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # MySQL 配置
    mysql_host: str = "localhost"
    mysql_port: int = 3306
    mysql_user: str
    mysql_password: str
    mysql_database: Optional[str] = None
    mysql_pool_size: int = 10
    mysql_pool_timeout: int = 30

    # AI 配置
    openai_api_key: str
    openai_api_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4o"
    openai_temperature: float = 0.0

    # 查询配置
    max_query_rows: int = 1000
    query_timeout_seconds: int = 30
    sql_validation_max_retries: int = 3

    # 敏感字段脱敏
    sensitive_fields: List[str] = [
        "password", "secret", "token", "api_key", "private_key"
    ]


settings = Settings()
