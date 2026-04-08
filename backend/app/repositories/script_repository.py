from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.core.identifiers import parse_uuid
from app.core.exceptions import NotFoundError
from app.models.company import Company
from app.models.script_batch import ScriptBatch
from app.models.script_candidate import ScriptCandidate as ScriptCandidateModel
from app.models.script_document import ScriptDocument
from app.models.script_request import ScriptRequest
from app.models.script_version import ScriptVersion
from app.schemas.script_document import ScriptDocumentResponse, ScriptVersionResponse
from app.schemas.script_generation import GenerateCandidatesRequest, ScriptCandidate


class ScriptRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def create_request(self, payload: GenerateCandidatesRequest) -> ScriptRequest:
        company_id = parse_uuid(payload.company_id, "company_id")
        self._ensure_company_exists(company_id)
        script_request = ScriptRequest(
            company_id=company_id,
            idea=payload.idea,
            platform=payload.platform,
            duration_seconds=payload.duration_seconds,
            media_goal=payload.media_goal,
        )
        self._db.add(script_request)
        self._db.flush()
        return script_request

    def create_batch(self, request_id: str) -> ScriptBatch:
        request_uuid = parse_uuid(request_id, "request_id")
        self._ensure_request_exists(request_uuid)
        batch_index_statement = select(func.coalesce(func.max(ScriptBatch.batch_index), 0) + 1).where(
            ScriptBatch.request_id == request_uuid
        )
        batch_index = self._db.scalar(batch_index_statement)
        batch = ScriptBatch(request_id=request_uuid, batch_index=int(batch_index or 1))
        self._db.add(batch)
        self._db.flush()
        return batch

    def save_candidates(self, batch_id: str, items: list[ScriptCandidate]) -> list[ScriptCandidate]:
        batch_uuid = parse_uuid(batch_id, "batch_id")
        saved_items: list[ScriptCandidate] = []
        for index, item in enumerate(items, start=1):
            candidate = ScriptCandidateModel(
                batch_id=batch_uuid,
                sequence_number=index,
                title=item.title,
                hook=item.hook,
                tone=item.tone,
                target_audience=item.target_audience,
                script_content=item.script_content,
                call_to_action=item.call_to_action,
                visual_suggestion=item.visual_suggestion,
            )
            self._db.add(candidate)
            self._db.flush()
            saved_items.append(ScriptCandidate.model_validate(candidate))
        return saved_items

    def create_document_from_candidate(self, candidate_id: str) -> ScriptDocumentResponse:
        candidate = self._get_candidate(candidate_id)
        document = ScriptDocument(
            company_id=candidate.batch.request.company_id,
            source_candidate_id=candidate.id,
        )
        self._db.add(document)
        self._db.flush()

        version = ScriptVersion(
            document_id=document.id,
            version_number=1,
            title=candidate.title,
            hook=candidate.hook,
            script_content=candidate.script_content,
            call_to_action=candidate.call_to_action,
            visual_suggestion=candidate.visual_suggestion,
        )
        self._db.add(version)
        self._db.flush()
        return self._build_document_response(document=document, version=version)

    def get_document(self, document_id: str) -> ScriptDocumentResponse:
        document = self._get_document(document_id)
        current_version = self._get_latest_version(document.id)
        return self._build_document_response(document=document, version=current_version)

    def create_new_version(
        self,
        document_id: str,
        version: ScriptVersionResponse,
    ) -> ScriptDocumentResponse:
        document = self._get_document(document_id)
        current_version = self._get_latest_version(document.id)
        next_version_number = current_version.version_number + 1
        version_model = ScriptVersion(
            document_id=document.id,
            version_number=next_version_number,
            title=version.title,
            hook=version.hook,
            script_content=version.script_content,
            call_to_action=version.call_to_action,
            visual_suggestion=version.visual_suggestion,
        )
        self._db.add(version_model)
        self._db.flush()
        return self._build_document_response(document=document, version=version_model)

    def _get_candidate(self, candidate_id: str) -> ScriptCandidateModel:
        statement = (
            select(ScriptCandidateModel)
            .options(joinedload(ScriptCandidateModel.batch).joinedload(ScriptBatch.request))
            .where(ScriptCandidateModel.id == parse_uuid(candidate_id, "candidate_id"))
        )
        candidate = self._db.scalar(statement)
        if candidate is None:
            raise NotFoundError("Script candidate not found.")
        return candidate

    def _get_document(self, document_id: str) -> ScriptDocument:
        statement = (
            select(ScriptDocument)
            .options(selectinload(ScriptDocument.versions))
            .where(ScriptDocument.id == parse_uuid(document_id, "document_id"))
        )
        document = self._db.scalar(statement)
        if document is None:
            raise NotFoundError("Script document not found.")
        return document

    def _get_version(self, document_id: str, version_id: str) -> ScriptVersion:
        statement = select(ScriptVersion).where(
            ScriptVersion.id == parse_uuid(version_id, "version_id"),
            ScriptVersion.document_id == parse_uuid(document_id, "document_id"),
        )
        version = self._db.scalar(statement)
        if version is None:
            raise NotFoundError("Script version not found.")
        return version

    def _ensure_company_exists(self, company_id) -> None:
        statement = select(Company.id).where(Company.id == company_id)
        company = self._db.scalar(statement)
        if company is None:
            raise NotFoundError("Company not found.")

    def _ensure_request_exists(self, request_id) -> None:
        statement = select(ScriptRequest.id).where(ScriptRequest.id == request_id)
        request = self._db.scalar(statement)
        if request is None:
            raise NotFoundError("Script request not found.")

    def _get_latest_version(self, document_id) -> ScriptVersion:
        statement = (
            select(ScriptVersion)
            .where(ScriptVersion.document_id == document_id)
            .order_by(ScriptVersion.version_number.desc())
            .limit(1)
        )
        version = self._db.scalar(statement)
        if version is None:
            raise NotFoundError("Script version not found.")
        return version

    def _build_document_response(
        self,
        document: ScriptDocument,
        version: ScriptVersion,
    ) -> ScriptDocumentResponse:
        current_version = ScriptVersionResponse.model_validate(version)
        candidate_id = document.source_candidate_id
        ordered_versions = sorted(document.versions, key=lambda item: item.version_number, reverse=True)
        return ScriptDocumentResponse(
            id=str(document.id),
            company_id=str(document.company_id),
            candidate_id=str(candidate_id) if candidate_id else "",
            current_version=current_version,
            versions=[ScriptVersionResponse.model_validate(item) for item in ordered_versions],
        )
