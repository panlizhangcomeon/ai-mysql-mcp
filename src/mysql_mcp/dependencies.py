from .services.database import DatabaseManager, db_manager
from .services.schema_cache import SchemaCacheService
from .services.ai_provider import AIProvider
from .services.sql_generator import SQLGeneratorService
from .services.sql_validator import SQLValidatorService
from .config import settings


# 全局服务实例
schema_cache_service: SchemaCacheService = None
ai_provider: AIProvider = None
sql_generator: SQLGeneratorService = None
sql_validator: SQLValidatorService = None


def setup_dependencies():
    global schema_cache_service, ai_provider, sql_generator, sql_validator

    schema_cache_service = SchemaCacheService(db_manager)
    ai_provider = AIProvider(
        api_key=settings.openai_api_key,
        base_url=settings.openai_api_base_url,
        model=settings.openai_model,
        temperature=settings.openai_temperature,
    )
    sql_generator = SQLGeneratorService(ai_provider, schema_cache_service)
    sql_validator = SQLValidatorService()


def get_schema_cache_service() -> SchemaCacheService:
    return schema_cache_service


def get_sql_generator() -> SQLGeneratorService:
    return sql_generator


def get_sql_validator() -> SQLValidatorService:
    return sql_validator
