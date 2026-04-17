import logging
from contextlib import asynccontextmanager
from fastmcp import FastMCP

from .config import settings
from .dependencies import setup_dependencies, get_schema_cache_service
from .services.database import db_manager
from .tools.query import query_database
from .tools.schema import list_databases, list_tables, refresh_schema

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(server: FastMCP):
    logger.info("正在启动 MySQL MCP Server...")
    await db_manager.initialize(
        host=settings.mysql_host,
        port=settings.mysql_port,
        user=settings.mysql_user,
        password=settings.mysql_password,
        database=settings.mysql_database,
        pool_size=settings.mysql_pool_size,
    )
    setup_dependencies()
    schema_cache_service = get_schema_cache_service()
    await schema_cache_service.load_all_databases()
    logger.info("MySQL MCP Server 启动完成")
    yield
    await db_manager.close()
    logger.info("MySQL MCP Server 已关闭")


mcp = FastMCP(
    name="mysql-mcp-server",
    lifespan=lifespan,
)


@mcp.tool()
async def query_database_tool(query: str, database: str = None, mode: str = "execute") -> dict:
    result = await query_database(query=query, database=database, mode=mode)
    return result.model_dump()


@mcp.tool()
async def list_databases_tool() -> list[str]:
    return list_databases()


@mcp.tool()
async def list_tables_tool(database: str) -> list[str]:
    return list_tables(database)


@mcp.tool()
async def refresh_schema_tool(database: str = None):
    await refresh_schema(database)
    return {"success": True, "message": "Schema 已刷新"}


if __name__ == "__main__":
    mcp.run()
