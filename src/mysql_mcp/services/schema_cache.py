from datetime import datetime
from typing import Optional
import logging

from ..models.schema import DatabaseSchema, TableInfo, ColumnInfo, IndexInfo

logger = logging.getLogger(__name__)


class SchemaCacheService:
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self._cache: dict[str, DatabaseSchema] = {}
        self._last_refresh: Optional[datetime] = None

    async def load_all_databases(self) -> dict[str, DatabaseSchema]:
        databases = await self._list_databases()
        for db_name in databases:
            await self.load_database_schema(db_name)
        self._last_refresh = datetime.now()
        return self._cache

    async def load_database_schema(self, database: str) -> DatabaseSchema:
        schema = DatabaseSchema(database=database, tables={})
        tables = await self._get_tables(database)
        for table_name, table_type, comment in tables:
            columns = await self._get_columns(database, table_name)
            indexes = await self._get_indexes(database, table_name)
            schema.tables[table_name] = TableInfo(
                name=table_name, type=table_type, columns=columns,
                indexes=indexes, comment=comment,
            )
        self._cache[database] = schema
        logger.info(f"已加载数据库 {database} 的 schema，共 {len(tables)} 个表/视图")
        return schema

    def get_schema(self, database: Optional[str] = None):
        """获取 schema 缓存（同步方法）"""
        if database:
            return self._cache.get(database)
        return self._cache

    async def refresh(self, database: Optional[str] = None):
        if database:
            await self.load_database_schema(database)
        else:
            await self.load_all_databases()

    async def _list_databases(self) -> list[str]:
        result = await self.db_manager.execute_query("SHOW DATABASES")
        return [row["Database"] for row in result]

    async def _get_tables(self, database: str) -> list[tuple]:
        result = await self.db_manager.execute_query(
            f"SHOW FULL TABLES FROM `{database}`"
        )
        return [(row[f"Tables_in_{database}"], row["Table_type"], row.get("Comment"))
                for row in result]

    async def _get_columns(self, database: str, table: str) -> list[ColumnInfo]:
        result = await self.db_manager.execute_query(
            f"SHOW FULL COLUMNS FROM `{database}`.`{table}`"
        )
        columns = []
        for row in result:
            columns.append(ColumnInfo(
                name=row["Field"],
                type=row["Type"],
                nullable=(row["Null"] == "YES"),
                default=row.get("Default"),
                comment=row.get("Comment"),
                is_primary_key=(row["Key"] == "PRI"),
                is_foreign_key=(row["Key"] == "MUL"),
            ))
        return columns

    async def _get_indexes(self, database: str, table: str) -> list[IndexInfo]:
        result = await self.db_manager.execute_query(
            f"SHOW INDEX FROM `{database}`.`{table}`"
        )
        indexes = {}
        for row in result:
            idx_name = row["Key_name"]
            if idx_name not in indexes:
                indexes[idx_name] = IndexInfo(
                    name=idx_name, columns=[],
                    is_unique=(row["Non_unique"] == 0), index_type="BTREE",
                )
            indexes[idx_name].columns.append(row["Column_name"])
        return list(indexes.values())
