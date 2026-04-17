import aiomysql
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Optional
import logging

logger = logging.getLogger(__name__)


class DatabaseManager:
    def __init__(self):
        self._pool: Optional[aiomysql.Pool] = None

    async def initialize(self, host: str, port: int, user: str, password: str,
                        database: Optional[str] = None, pool_size: int = 10):
        self._pool = await aiomysql.create_pool(
            host=host, port=port, user=user, password=password, db=database,
            minsize=1, maxsize=pool_size, autocommit=True, charset="utf8mb4",
        )
        logger.info(f"数据库连接池初始化完成: {host}:{port}/{database}")

    async def close(self):
        if self._pool:
            self._pool.close()
            await self._pool.wait_closed()
            logger.info("数据库连接池已关闭")

    @asynccontextmanager
    async def connection(self) -> AsyncGenerator[aiomysql.Connection, None]:
        async with self._pool.acquire() as conn:
            yield conn

    @asynccontextmanager
    async def cursor(self, conn: aiomysql.Connection):
        async with conn.cursor(aiomysql.DictCursor) as cursor:
            yield cursor

    async def execute_query(self, sql: str, params: tuple = None) -> list[dict]:
        async with self.connection() as conn:
            async with self.cursor(conn) as cursor:
                await cursor.execute(sql, params)
                return await cursor.fetchall()

    async def health_check(self) -> bool:
        try:
            async with self.connection() as conn:
                async with self.cursor(conn) as cursor:
                    await cursor.execute("SELECT 1")
                    return True
        except Exception as e:
            logger.error(f"数据库健康检查失败: {e}")
            return False


db_manager = DatabaseManager()
