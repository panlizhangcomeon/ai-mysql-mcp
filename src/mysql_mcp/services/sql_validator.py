import sqlglot
from sqlglot.errors import ParseError, TokenError
import logging
import re

logger = logging.getLogger(__name__)


class SQLValidationError(Exception):
    def __init__(self, message: str, sql: str):
        super().__init__(message)
        self.sql = sql


class SQLValidatorService:
    """SQL 语法校验服务"""

    # 只允许的语句类型（查询类）
    ALLOWED_STATEMENT_TYPES = {
        "SELECT",      # SELECT 查询
        "SHOW",        # SHOW 命令（SHOW TABLES, SHOW CREATE TABLE, SHOW COLUMNS 等）
        "DESCRIBE",    # DESCRIBE 表结构
        "EXPLAIN",    # EXPLAIN 查询计划
    }

    def validate(self, sql: str) -> sqlglot.expressions.Expression:
        """
        校验 SQL 语句

        1. 清理 SQL 字符串
        2. 解析 SQL
        3. 校验语句类型
        4. 安全检查
        """
        # 1. 清理 SQL 字符串
        sql = self._clean_sql(sql)

        # 2. 解析 SQL
        try:
            statements = sqlglot.parse(sql, dialect="mysql")
        except TokenError as e:
            raise SQLValidationError(f"SQL 词法分析错误: {e}", sql)
        except ParseError as e:
            raise SQLValidationError(f"SQL 语法错误: {e}", sql)

        if not statements:
            raise SQLValidationError("无法解析 SQL 语句", sql)

        statement = statements[0]
        statement_type = type(statement).__name__.upper()

        # 3. 校验语句类型
        if statement_type not in self.ALLOWED_STATEMENT_TYPES:
            raise SQLValidationError(
                f"不支持的 SQL 类型: {statement_type}，仅允许 SELECT/SHOW/DESCRIBE/EXPLAIN",
                sql
            )

        # 4. 安全检查 - 检查是否有危险操作
        self._check_security(sql, statement_type)

        logger.info(f"SQL 校验通过: {sql[:100]}...")
        return statement

    def _clean_sql(self, sql: str) -> str:
        """清理 SQL 字符串"""
        if not sql:
            return sql

        # 去除首尾空白
        sql = sql.strip()

        # 去除常见的 markdown 代码块标记
        if sql.startswith("```sql"):
            sql = sql[6:]
        elif sql.startswith("```"):
            sql = sql[3:]

        if sql.endswith("```"):
            sql = sql[:-3]

        sql = sql.strip()

        # 移除首尾的分号
        sql = sql.rstrip(';').strip()

        return sql

    def _check_security(self, sql: str, statement_type: str):
        """安全检查"""
        sql_upper = sql.upper()

        # 危险操作模式（更精确的匹配）
        dangerous_patterns = [
            (r'\bINSERT\s+INTO', "INSERT INTO 禁止使用"),
            (r'\bUPDATE\s+\w+\s+SET', "UPDATE 禁止使用"),
            (r'\bDELETE\s+FROM', "DELETE FROM 禁止使用"),
            (r'\bDROP\s+(TABLE|DATABASE|INDEX|VIEW)', "DROP 禁止使用"),
            (r'\bTRUNCATE\s+', "TRUNCATE 禁止使用"),
            (r'\bALTER\s+', "ALTER 禁止使用"),
            (r'\bGRANT\s+', "GRANT 禁止使用"),
            (r'\bREVOKE\s+', "REVOKE 禁止使用"),
            (r'\bREPLACE\s+INTO', "REPLACE INTO 禁止使用"),
        ]

        for pattern, message in dangerous_patterns:
            if re.search(pattern, sql_upper, re.IGNORECASE):
                raise SQLValidationError(f"禁止的危险操作: {message}", sql)

    def validate_and_raise(self, sql: str):
        """校验并直接抛出异常"""
        self.validate(sql)

    def is_valid(self, sql: str) -> bool:
        """校验并返回布尔值"""
        try:
            self.validate(sql)
            return True
        except SQLValidationError:
            return False
