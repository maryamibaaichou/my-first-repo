from pydantic import BaseModel
from typing import List, Optional, Any


class QueryRequest(BaseModel):
    db_name: str = "aviation"
    target_tables: List[str] = []
    user_query: str


class QueryResponse(BaseModel):
    status: str
    db_name: str
    used_tables: Any
    user_query: str
    generated_hql: str
    data: List[dict]
    columns: List[str]
    execution_time_ms: float
    correction_attempts: int = 0
