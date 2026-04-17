from typing import Optional
from ..dependencies import get_schema_cache_service


def list_databases() -> list[str]:
    schema_cache_service = get_schema_cache_service()
    if not schema_cache_service:
        return []
    schemas = schema_cache_service.get_schema()
    return list(schemas.keys()) if schemas else []


def list_tables(database: str) -> list[str]:
    schema_cache_service = get_schema_cache_service()
    if not schema_cache_service:
        return []
    schema = schema_cache_service.get_schema(database)
    if not schema:
        return []
    return list(schema.tables.keys())


async def refresh_schema(database: Optional[str] = None):
    schema_cache_service = get_schema_cache_service()
    if schema_cache_service:
        await schema_cache_service.refresh(database)
    return {"success": True}
