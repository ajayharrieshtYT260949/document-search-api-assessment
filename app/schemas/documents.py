
from pydantic import BaseModel


class DocumentInfo(BaseModel):
    source: str
    doc_type: str
    chunk_count: int
