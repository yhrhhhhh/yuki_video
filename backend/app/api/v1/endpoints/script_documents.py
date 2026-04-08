from fastapi import APIRouter, Depends, status

from app.schemas.script_document import (
    CreateScriptDocumentRequest,
    ScriptDocumentResponse,
    UpdateScriptVersionRequest,
)
from app.services.script_document_service import (
    ScriptDocumentService,
    get_script_document_service,
)

router = APIRouter()


@router.post(
    "",
    response_model=ScriptDocumentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Select a candidate and create a script document",
)
def create_script_document(
    payload: CreateScriptDocumentRequest,
    service: ScriptDocumentService = Depends(get_script_document_service),
) -> ScriptDocumentResponse:
    return service.create_from_candidate(payload)


@router.get(
    "/{document_id}",
    response_model=ScriptDocumentResponse,
    summary="Get a script document with latest version",
)
def get_script_document(
    document_id: str,
    service: ScriptDocumentService = Depends(get_script_document_service),
) -> ScriptDocumentResponse:
    return service.get_document(document_id)


@router.post(
    "/{document_id}/versions",
    response_model=ScriptDocumentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new script version",
)
def create_script_version(
    document_id: str,
    payload: UpdateScriptVersionRequest,
    service: ScriptDocumentService = Depends(get_script_document_service),
) -> ScriptDocumentResponse:
    return service.create_version(document_id=document_id, payload=payload)
