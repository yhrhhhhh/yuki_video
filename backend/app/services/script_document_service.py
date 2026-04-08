from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.repositories.script_repository import ScriptRepository
from app.schemas.script_document import (
    CreateScriptDocumentRequest,
    ScriptDocumentResponse,
    ScriptVersionResponse,
    UpdateScriptVersionRequest,
)


class ScriptDocumentService:
    def __init__(self, repository: ScriptRepository, db: Session) -> None:
        self._repository = repository
        self._db = db

    def create_from_candidate(
        self,
        payload: CreateScriptDocumentRequest,
    ) -> ScriptDocumentResponse:
        try:
            document = self._repository.create_document_from_candidate(payload.candidate_id)
            self._db.commit()
        except Exception:
            self._db.rollback()
            raise
        return document

    def get_document(self, document_id: str) -> ScriptDocumentResponse:
        return self._repository.get_document(document_id)

    def create_version(
        self,
        document_id: str,
        payload: UpdateScriptVersionRequest,
    ) -> ScriptDocumentResponse:
        version = ScriptVersionResponse(
            id="pending-version-id",
            version_number=0,
            title=payload.title,
            hook=payload.hook,
            script_content=payload.script_content,
            call_to_action=payload.call_to_action,
            visual_suggestion=payload.visual_suggestion,
        )
        try:
            document = self._repository.create_new_version(
                document_id=document_id,
                version=version,
            )
            self._db.commit()
        except Exception:
            self._db.rollback()
            raise
        return document


def get_script_document_service(db: Session = Depends(get_db)) -> ScriptDocumentService:
    return ScriptDocumentService(repository=ScriptRepository(db=db), db=db)
