
from fastapi import APIRouter, Depends, Request

from app.schemas.search import (
    SearchRequest,
    SearchResponse
)
from app.security import verify_api_key

router = APIRouter()


@router.post(
    "/search",
    response_model=SearchResponse,
    dependencies=[Depends(verify_api_key)]
)
async def search_documents(
    payload: SearchRequest,
    request: Request
):
    service = request.app.state.search_service

    return await service.search(payload)
