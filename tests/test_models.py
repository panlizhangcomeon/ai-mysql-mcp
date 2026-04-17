import pytest
import sys
import os

# 添加 src 目录到 path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from mysql_mcp.models.schema import ColumnInfo, IndexInfo, TableInfo, DatabaseSchema
from mysql_mcp.models.response import QueryResult, QueryResponse


class TestSchemaModels:
    """Schema 数据模型测试"""

    def test_column_info_creation(self):
        """测试 ColumnInfo 创建"""
        col = ColumnInfo(
            name="id",
            type="int",
            nullable=False,
            is_primary_key=True
        )
        assert col.name == "id"
        assert col.type == "int"
        assert col.is_primary_key is True
        assert col.nullable is False

    def test_column_info_optional_fields(self):
        """测试 ColumnInfo 可选字段"""
        col = ColumnInfo(name="name", type="varchar(255)")
        assert col.nullable is True
        assert col.default is None
        assert col.comment is None
        assert col.is_primary_key is False

    def test_index_info_creation(self):
        """测试 IndexInfo 创建"""
        idx = IndexInfo(
            name="idx_name",
            columns=["name", "email"],
            is_unique=True
        )
        assert idx.name == "idx_name"
        assert idx.columns == ["name", "email"]
        assert idx.is_unique is True
        assert idx.index_type == "BTREE"

    def test_table_info_creation(self):
        """测试 TableInfo 创建"""
        table = TableInfo(
            name="users",
            type="TABLE",
            columns=[
                ColumnInfo(name="id", type="int", is_primary_key=True),
                ColumnInfo(name="name", type="varchar(255)"),
            ]
        )
        assert table.name == "users"
        assert table.type == "TABLE"
        assert len(table.columns) == 2
        assert table.indexes == []

    def test_database_schema_creation(self):
        """测试 DatabaseSchema 创建"""
        schema = DatabaseSchema(
            database="test_db",
            tables={
                "users": TableInfo(name="users", type="TABLE")
            }
        )
        assert schema.database == "test_db"
        assert "users" in schema.tables


class TestResponseModels:
    """响应数据模型测试"""

    def test_query_result_creation(self):
        """测试 QueryResult 创建"""
        result = QueryResult(
            columns=["id", "name"],
            rows=[{"id": 1, "name": "test"}],
            row_count=1,
            execution_time_ms=10.5
        )
        assert result.columns == ["id", "name"]
        assert result.row_count == 1
        assert result.execution_time_ms == 10.5

    def test_query_response_success(self):
        """测试成功的 QueryResponse"""
        response = QueryResponse(
            success=True,
            sql="SELECT * FROM users",
            mode="execute",
            original_query="查看所有用户"
        )
        assert response.success is True
        assert response.data is None

    def test_query_response_with_data(self):
        """测试带数据的 QueryResponse"""
        data = QueryResult(
            columns=["id", "name"],
            rows=[{"id": 1, "name": "test"}],
            row_count=1,
            execution_time_ms=10.0
        )
        response = QueryResponse(
            success=True,
            sql="SELECT * FROM users",
            mode="execute",
            data=data,
            original_query="查看所有用户"
        )
        assert response.data is not None
        assert response.data.row_count == 1

    def test_query_response_error(self):
        """测试错误的 QueryResponse"""
        response = QueryResponse(
            success=False,
            error="SQL validation failed",
            original_query="DROP TABLE users",
            attempts=3
        )
        assert response.success is False
        assert response.error == "SQL validation failed"
        assert response.attempts == 3
