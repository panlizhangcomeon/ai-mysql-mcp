from pydantic import BaseModel, Field
from typing import Optional, Literal, List, Dict
from datetime import datetime


class ColumnInfo(BaseModel):
    name: str
    type: str
    nullable: bool = True
    default: Optional[str] = None
    comment: Optional[str] = None
    is_primary_key: bool = False
    is_foreign_key: bool = False


class IndexInfo(BaseModel):
    name: str
    columns: List[str]
    is_unique: bool = False
    index_type: str = "BTREE"


class TableInfo(BaseModel):
    name: str
    type: str  # TABLE, VIEW, SYSTEM VIEW, BASE TABLE 等
    columns: List[ColumnInfo] = Field(default_factory=list)
    indexes: List[IndexInfo] = Field(default_factory=list)
    comment: Optional[str] = None


class DatabaseSchema(BaseModel):
    database: str
    tables: Dict[str, TableInfo] = Field(default_factory=dict)
    last_refreshed: Optional[datetime] = None
