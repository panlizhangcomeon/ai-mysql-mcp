import pytest
import sys
import os

# 添加 src 目录到 path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from mysql_mcp.services.sql_generator import SQLGeneratorService


class TestSQLGenerator:
    """SQL 生成服务测试"""

    def test_extract_sql_with_sql_markdown(self):
        """测试从 ```sql 代码块中提取 SQL"""
        generator = SQLGeneratorService.__new__(SQLGeneratorService)

        response = "```sql\nSELECT * FROM users\n```"
        result = generator._extract_sql(response)
        assert result == "SELECT * FROM users"

    def test_extract_sql_with_markdown(self):
        """测试从 ``` 代码块中提取 SQL"""
        generator = SQLGeneratorService.__new__(SQLGeneratorService)

        response = "```\nSELECT * FROM users\n```"
        result = generator._extract_sql(response)
        assert result == "SELECT * FROM users"

    def test_extract_sql_without_markdown(self):
        """测试从纯文本中提取 SQL"""
        generator = SQLGeneratorService.__new__(SQLGeneratorService)

        response = "SELECT * FROM users WHERE id = 1"
        result = generator._extract_sql(response)
        assert result == "SELECT * FROM users WHERE id = 1"

    def test_extract_sql_with_leading_whitespace(self):
        """测试提取带空白的 SQL"""
        generator = SQLGeneratorService.__new__(SQLGeneratorService)

        response = "  SELECT * FROM users  "
        result = generator._extract_sql(response)
        assert result == "SELECT * FROM users"

    def test_extract_sql_with_explanation(self):
        """测试从带解释的响应中提取 SQL（取最后一段）"""
        generator = SQLGeneratorService.__new__(SQLGeneratorService)

        response = "这是一个查询用户的 SQL：\nSELECT * FROM users WHERE active = 1"
        result = generator._extract_sql(response)
        assert "SELECT" in result
