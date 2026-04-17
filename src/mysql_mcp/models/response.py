from pydantic import BaseModel
from typing import Optional, List, Dict, Any


class QueryResult(BaseModel):
    columns: List[str]
    rows: List[Dict[str, Any]]
    row_count: int
    execution_time_ms: float


class QueryResponse(BaseModel):
    success: bool
    sql: Optional[str] = None
    mode: str = "execute"
    data: Optional[QueryResult] = None
    error: Optional[str] = None
    original_query: str
    attempts: int = 1
