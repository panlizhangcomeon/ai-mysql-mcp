import logging
from typing import Optional

from .ai_provider import AIProvider
from .schema_cache import SchemaCacheService

logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """你是一个 MySQL SQL 生成专家。根据用户提出的问题，结合提供的数据库 schema，生成对应的 SELECT 查询语句。

## 严格规则
1. **只生成 SELECT 语句**，禁止生成任何 UPDATE、DELETE、INSERT、DROP、ALTER、CREATE、TRUNCATE 等语句
2. 生成的所有 SQL 必须语法正确，可直接执行
3. 使用标准的 MySQL 语法
4. 合理使用 JOIN、GROUP BY、ORDER BY、LIMIT 等子句

## 输出格式
只返回 SQL 语句本身，不要包含任何解释、markdown 代码块或其他内容。

## Schema 信息
{schema_context}
"""


class SQLGeneratorService:
    def __init__(self, ai_provider: AIProvider, schema_cache: SchemaCacheService):
        self.ai_provider = ai_provider
        self.schema_cache = schema_cache

    def _build_schema_context(self, database: Optional[str] = None) -> str:
        schemas = self.schema_cache.get_schema(database)
        if not schemas:
            return "无可用的数据库 schema 信息"

        # 如果指定了 database，返回的是单个 DatabaseSchema，需要包装成 dict
        if database and not isinstance(schemas, dict):
            schemas = {database: schemas}

        context_parts = []
        for db_name, schema in schemas.items():
            context_parts.append(f"### 数据库: {db_name}")
            for table_name, table in schema.tables.items():
                context_parts.append(f"\n#### 表: {table_name} ({table.type})")
                if table.comment:
                    context_parts.append(f"注释: {table.comment}")

                cols = []
                for col in table.columns:
                    col_str = f"  - {col.name}: {col.type}"
                    if col.is_primary_key:
                        col_str += " [PK]"
                    if col.comment:
                        col_str += f" ({col.comment})"
                    cols.append(col_str)
                context_parts.append("\n".join(cols))

                if table.indexes:
                    idx_info = [f"  索引: {idx.name}({', '.join(idx.columns)})"
                               for idx in table.indexes]
                    context_parts.append("\n".join(idx_info))

        return "\n".join(context_parts)

    async def generate_sql(self, user_query: str, database: Optional[str] = None) -> str:
        schema_context = self._build_schema_context(database)
        user_prompt = f"用户问题: {user_query}"

        try:
            response = await self.ai_provider.chat(
                system_prompt=SYSTEM_PROMPT.format(schema_context=schema_context),
                user_prompt=user_prompt,
            )
            return self._extract_sql(response)
        except Exception as e:
            logger.error(f"SQL 生成失败: {e}")
            raise

    def _extract_sql(self, response: str) -> str:
        sql = response.strip()
        # 去除 markdown 代码块
        if sql.startswith("```sql"):
            sql = sql[6:]  # "```sql" 是 6 个字符
        elif sql.startswith("```"):
            sql = sql[3:]
        if sql.endswith("```"):
            sql = sql[:-3]
        return sql.strip()
