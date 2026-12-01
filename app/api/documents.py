
import asyncio
import tempfile

from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Request,
    UploadFile,
    status
)

from app.schemas.documents import DocumentInfo
from app.security import verify_api_key


router = APIRouter()

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


@router.get(
    "/documents",
    response_model=list[DocumentInfo],
    dependencies=[Depends(verify_api_key)]
)
async def list_documents(request: Request):

    store = request.app.state.qdrant_store

    return await asyncio.to_thread(
        store.list_documents
    )


@router.post(
    "/documents",
    dependencies=[Depends(verify_api_key)]
)
async def upload_document(
    request: Request,
    file: UploadFile = File(...)
):

    filename = Path(file.filename or "").name

    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail="Unsupported file type. Upload PDF, DOCX or TXT."
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    try:

        with tempfile.TemporaryDirectory() as temp_dir:

            file_path = Path(temp_dir) / filename

            file_path.write_bytes(content)

            service = request.app.state.document_service

            chunk_count = await service.ingest(
                file_path=file_path,
                source=filename
            )

        return {
            "message": "Document indexed successfully",
            "source": filename,
            "doc_type": extension[1:].upper(),
            "chunks_created": chunk_count
        }

    except ValueError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except HTTPException:
        raise

    except Exception as exc:

        raise HTTPException(
            status_code=503,
            detail="Document indexing failed. Check Ollama and Qdrant."
        ) from exc


@router.delete(
    "/documents/{source}",
    dependencies=[Depends(verify_api_key)]
)
async def delete_document(
    source: str,
    request: Request
):

    if not source.strip():
        raise HTTPException(
            status_code=400,
            detail="Document source cannot be empty."
        )

    store = request.app.state.qdrant_store

    try:

        await asyncio.to_thread(
            store.delete_document,
            source
        )

        return {
            "message": "Document deleted successfully",
            "source": source
        }

    except Exception as exc:

        raise HTTPException(
            status_code=503,
            detail="Document deletion failed."
        ) from exc
