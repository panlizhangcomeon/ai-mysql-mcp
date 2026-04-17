from typing import Optional
import logging

from ..services.database import db_manager
from ..services.sql_generator import SQLGeneratorService
from ..services.sql_validator import SQLValidatorService, SQLValidationError
from ..config import settings
from ..models.response import QueryResponse, QueryResult
from ..dependencies import get_sql_generator, get_sql_validator

logger = logging.getLogger(__name__)


async def query_database(
    query: str,
    database: Optional[str] = None,
    mode: str = "execute",
) -> QueryResponse:
    sql_generator = get_sql_generator()
    sql_validator = get_sql_validator()

    attempts = 0
    max_retries = settings.sql_validation_max_retries

    while attempts < max_retries:
        attempts += 1
        try:
            sql = await sql_generator.generate_sql(query, database)
            sql_validator.validate(sql)

            if mode == "sql_only":
                return QueryResponse(
                    success=True, sql=sql, mode=mode,
                    original_query=query, attempts=attempts,
                )

            result = await db_manager.execute_query(sql)
            sanitized_result = _sanitize_result(result)

            if len(sanitized_result) > settings.max_query_rows:
                sanitized_result = sanitized_result[:settings.max_query_rows]

            columns = list(sanitized_result[0].keys()) if sanitized_result else []
            return QueryResponse(
                success=True, sql=sql, mode=mode,
                data=QueryResult(
                    columns=columns, rows=sanitized_result,
                    row_count=len(sanitized_result), execution_time_ms=0,
                ),
                original_query=query, attempts=attempts,
            )

        except SQLValidationError as e:
            logger.warning(f"SQL 校验失败 (尝试 {attempts}/{max_retries}): {e}")
            if attempts >= max_retries:
                return QueryResponse(
                    success=False, error=f"SQL 校验失败: {e}",
                    original_query=query, attempts=attempts,
                )

    return QueryResponse(
        success=False, error="达到最大重试次数",
        original_query=query, attempts=attempts,
    )


def _sanitize_result(result: list[dict]) -> list[dict]:
    if not result:
        return result
    sanitized = []
    for row in result:
        sanitized_row = {}
        for key, value in row.items():
            if any(field in key.lower() for field in settings.sensitive_fields):
                sanitized_row[key] = "***REDACTED***"
            else:
                sanitized_row[key] = value
        sanitized.append(sanitized_row)
    return sanitized
