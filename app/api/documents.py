
import asyncio

from fastapi import APIRouter, Depends, Request

from app.schemas.documents import DocumentInfo
from app.security import verify_api_key

router = APIRouter()


@router.get(
    "/documents",
    response_model=list[DocumentInfo],
    dependencies=[Depends(verify_api_key)]
)
async def list_documents(request: Request):

    store = request.app.state.qdrant_store

    documents = await asyncio.to_thread(
        store.list_documents
    )

    return documents
