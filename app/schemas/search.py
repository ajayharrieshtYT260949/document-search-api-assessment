
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class SearchRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    query: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Text to search for"
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=20
    )

    doc_type: Optional[str] = Field(
        default=None,
        min_length=1
    )

    source: Optional[str] = Field(
        default=None,
        min_length=1
    )

    min_score: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0
    )


class SearchResult(BaseModel):
    source: str
    page: int
    section: str
    score: float
    text: str


class SearchResponse(BaseModel):
    query: str
    total_results: int
    results: list[SearchResult]
