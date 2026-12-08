from pydantic import BaseModel, Field
from typing import Any, Optional

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=5000)

class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000)
    limit: int = Field(default=5, ge=1, le=20)

class PredictionRequest(BaseModel):
    kind: str = Field(..., description="churn, revenue, segmentation or ticket")

class DocumentAnalysisRequest(BaseModel):
    file_name: str = Field(..., min_length=1, max_length=255)