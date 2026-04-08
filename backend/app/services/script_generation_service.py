from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.integrations.llm.router_service import LLMRouterService, get_llm_router_service
from app.repositories.company_repository import CompanyRepository
from app.repositories.script_repository import ScriptRepository
from app.schemas.script_generation import (
    GenerateCandidatesRequest,
    GenerateCandidatesResponse,
    RefreshCandidatesRequest,
)


class ScriptGenerationService:
    def __init__(
        self,
        repository: ScriptRepository,
        company_repository: CompanyRepository,
        llm_router: LLMRouterService,
        db: Session,
    ) -> None:
        self._repository = repository
        self._company_repository = company_repository
        self._llm_router = llm_router
        self._db = db

    def generate_candidates(
        self,
        payload: GenerateCandidatesRequest,
    ) -> GenerateCandidatesResponse:
        try:
            request = self._repository.create_request(payload)
            batch = self._repository.create_batch(str(request.id))
            company_profile = self._company_repository.get_company_profile(payload.company_id)
            items = self._llm_router.generate_script_candidates(payload, company_profile)
            saved_items = self._repository.save_candidates(batch_id=str(batch.id), items=items)
            self._db.commit()
        except Exception:
            self._db.rollback()
            raise
        return GenerateCandidatesResponse(
            request_id=str(request.id),
            batch_id=str(batch.id),
            items=saved_items,
        )

    def refresh_candidates(
        self,
        payload: RefreshCandidatesRequest,
    ) -> GenerateCandidatesResponse:
        try:
            batch = self._repository.create_batch(payload.request_id)
            company_profile = self._company_repository.get_company_profile(payload.company_id)
            items = self._llm_router.generate_script_candidates(payload, company_profile)
            saved_items = self._repository.save_candidates(batch_id=str(batch.id), items=items)
            self._db.commit()
        except Exception:
            self._db.rollback()
            raise
        return GenerateCandidatesResponse(
            request_id=payload.request_id,
            batch_id=str(batch.id),
            items=saved_items,
        )


def get_script_generation_service(
    db: Session = Depends(get_db),
) -> ScriptGenerationService:
    return ScriptGenerationService(
        repository=ScriptRepository(db=db),
        company_repository=CompanyRepository(db=db),
        llm_router=get_llm_router_service(),
        db=db,
    )
