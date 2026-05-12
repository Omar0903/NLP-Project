# TIP: Initialize package exports here.
from pydantic import BaseModel

class QueryRequest(BaseModel):
    query: str
    top_k: int = 5

class EvaluateRequest(BaseModel):
    top_k: int = 5