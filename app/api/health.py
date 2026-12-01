
from fastapi import APIRouter, Request

router = APIRouter()


@router.get("/health")
async def health(request: Request):

    return {
        "status": "healthy",
        "service": "Document Search API",
        "embedding_model": request.app.state.embedding_service.model,
        "database": "Qdrant"
    }
