import pytest
import sys
import os

# 添加 src 目录到 path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from mysql_mcp.services.sql_validator import SQLValidatorService, SQLValidationError


class TestSQLValidator:
    """SQL 校验服务测试"""

    def setup_method(self):
        self.validator = SQLValidatorService()

    # ===== 有效的 SELECT 语句 =====
    def test_valid_select_simple(self):
        """测试简单的 SELECT 语句"""
        sql = "SELECT * FROM users WHERE id = 1"
        assert self.validator.is_valid(sql) is True

    def test_valid_select_with_join(self):
        """测试带 JOIN 的 SELECT 语句"""
        sql = "SELECT u.name, o.total FROM users u JOIN orders o ON u.id = o.user_id"
        assert self.validator.is_valid(sql) is True

    def test_valid_select_with_aggregation(self):
        """测试带聚合函数的 SELECT 语句"""
        sql = "SELECT COUNT(*), SUM(total) FROM orders GROUP BY user_id HAVING COUNT(*) > 5"
        assert self.validator.is_valid(sql) is True

    def test_valid_select_with_order_by_limit(self):
        """测试带 ORDER BY 和 LIMIT 的 SELECT"""
        sql = "SELECT * FROM users ORDER BY created_time DESC LIMIT 10"
        assert self.validator.is_valid(sql) is True

    def test_valid_select_with_subquery(self):
        """测试带子查询的 SELECT"""
        sql = "SELECT * FROM users WHERE id IN (SELECT user_id FROM orders WHERE total > 100)"
        assert self.validator.is_valid(sql) is True

    # ===== 有效的 SHOW 语句 =====
    def test_valid_show_create_table(self):
        """测试 SHOW CREATE TABLE"""
        sql = "SHOW CREATE TABLE km_work.life_records"
        assert self.validator.is_valid(sql) is True

    def test_valid_show_tables(self):
        """测试 SHOW TABLES"""
        sql = "SHOW TABLES FROM km_work"
        assert self.validator.is_valid(sql) is True

    def test_valid_show_columns(self):
        """测试 SHOW COLUMNS"""
        sql = "SHOW COLUMNS FROM users FROM km_work"
        assert self.validator.is_valid(sql) is True

    def test_valid_show_databases(self):
        """测试 SHOW DATABASES"""
        sql = "SHOW DATABASES"
        assert self.validator.is_valid(sql) is True

    def test_valid_show_indexes(self):
        """测试 SHOW INDEX"""
        sql = "SHOW INDEX FROM users FROM km_work"
        assert self.validator.is_valid(sql) is True

    # ===== 有效的 DESCRIBE/EXPLAIN =====
    def test_valid_describe_table(self):
        """测试 DESCRIBE 表"""
        sql = "DESCRIBE km_work.users"
        assert self.validator.is_valid(sql) is True

    def test_valid_explain(self):
        """测试 EXPLAIN"""
        sql = "EXPLAIN SELECT * FROM users"
        assert self.validator.is_valid(sql) is True

    # ===== 无效的 INSERT =====
    def test_invalid_insert(self):
        """测试 INSERT 语句被拒绝"""
        sql = "INSERT INTO users (name) VALUES ('test')"
        assert self.validator.is_valid(sql) is False

    def test_invalid_insert_within_select(self):
        """测试包含 INSERT 关键字的语句被拒绝"""
        sql = "SELECT * FROM (INSERT INTO users VALUES(1)) AS t"
        assert self.validator.is_valid(sql) is False

    # ===== 无效的 UPDATE =====
    def test_invalid_update(self):
        """测试 UPDATE 语句被拒绝"""
        sql = "UPDATE users SET name = 'test' WHERE id = 1"
        assert self.validator.is_valid(sql) is False

    # ===== 无效的 DELETE =====
    def test_invalid_delete(self):
        """测试 DELETE 语句被拒绝"""
        sql = "DELETE FROM users WHERE id = 1"
        assert self.validator.is_valid(sql) is False

    # ===== 无效的 DROP =====
    def test_invalid_drop_table(self):
        """测试 DROP TABLE 被拒绝"""
        sql = "DROP TABLE users"
        assert self.validator.is_valid(sql) is False

    def test_invalid_drop_database(self):
        """测试 DROP DATABASE 被拒绝"""
        sql = "DROP DATABASE mydb"
        assert self.validator.is_valid(sql) is False

    # ===== 无效的 TRUNCATE =====
    def test_invalid_truncate(self):
        """测试 TRUNCATE 被拒绝"""
        sql = "TRUNCATE TABLE users"
        assert self.validator.is_valid(sql) is False

    # ===== 无效的 ALTER =====
    def test_invalid_alter(self):
        """测试 ALTER TABLE 被拒绝"""
        sql = "ALTER TABLE users ADD COLUMN age INT"
        assert self.validator.is_valid(sql) is False

    # ===== SQL 清理测试 =====
    def test_clean_sql_with_markdown(self):
        """测试清理带 markdown 代码块的 SQL"""
        sql = "```sql\nSELECT * FROM users\n```"
        assert self.validator.is_valid(sql) is True

    def test_clean_sql_with_trailing_semicolon(self):
        """测试清理带分号的 SQL"""
        sql = "SELECT * FROM users;"
        assert self.validator.is_valid(sql) is True

    def test_clean_sql_with_whitespace(self):
        """测试清理带空白的 SQL"""
        sql = "  SELECT * FROM users  "
        assert self.validator.is_valid(sql) is True

    # ===== 语法错误测试 =====
    def test_invalid_syntax_error(self):
        """测试语法错误的 SQL"""
        sql = "SELECT * FORM users"  # FORM 应该是 FROM
        assert self.validator.is_valid(sql) is False

    def test_empty_sql(self):
        """测试空 SQL"""
        assert self.validator.is_valid("") is False
        assert self.validator.is_valid("   ") is False

    # ===== 验证抛出异常 =====
    def test_validate_and_raise_valid(self):
        """测试 validate_and_raise 对有效 SQL 不抛异常"""
        sql = "SELECT * FROM users"
        self.validator.validate_and_raise(sql)  # 不应抛出异常

    def test_validate_and_raise_invalid(self):
        """测试 validate_and_raise 对无效 SQL 抛异常"""
        sql = "DELETE FROM users"
        with pytest.raises(SQLValidationError) as exc_info:
            self.validator.validate_and_raise(sql)
        assert "DELETE" in str(exc_info.value)

    # ===== 安全模式测试 =====
    def test_allows_created_time_in_select(self):
        """测试允许 SELECT 中包含 created_time 字段"""
        sql = "SELECT id, name, created_time FROM users WHERE created_time > '2024-01-01'"
        assert self.validator.is_valid(sql) is True

    def test_allows_show_with_create(self):
        """测试允许 SHOW CREATE TABLE"""
        sql = "SHOW CREATE TABLE mydb.mytable"
        assert self.validator.is_valid(sql) is True
