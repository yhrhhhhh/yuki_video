from fastapi import APIRouter, Depends, status

from app.schemas.script_generation import (
    GenerateCandidatesRequest,
    GenerateCandidatesResponse,
    RefreshCandidatesRequest,
)
from app.services.script_generation_service import (
    ScriptGenerationService,
    get_script_generation_service,
)

router = APIRouter()


@router.post(
    "/batches",
    response_model=GenerateCandidatesResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new script candidate batch",
)
def create_batch(
    payload: GenerateCandidatesRequest,
    service: ScriptGenerationService = Depends(get_script_generation_service),
) -> GenerateCandidatesResponse:
    return service.generate_candidates(payload)


@router.post(
    "/batches/refresh",
    response_model=GenerateCandidatesResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Regenerate a fresh batch of candidates",
)
def refresh_batch(
    payload: RefreshCandidatesRequest,
    service: ScriptGenerationService = Depends(get_script_generation_service),
) -> GenerateCandidatesResponse:
    return service.refresh_candidates(payload)
