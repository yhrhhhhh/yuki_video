from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import NotFoundError
from app.core.identifiers import parse_uuid
from app.domain.enums import TaskStatus
from app.models.company import Company
from app.models.media_task import MediaTask
from app.models.script_document import ScriptDocument
from app.models.script_version import ScriptVersion
from app.schemas.media_task import CreateMediaTaskRequest, MediaGenerationSource, MediaTaskResponse


class MediaTaskRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def create_task(
        self,
        payload: CreateMediaTaskRequest,
        provider: str,
        external_task_id: str | None,
    ) -> MediaTaskResponse:
        self._ensure_version(payload.document_id, payload.version_id)
        task = MediaTask(
            document_id=parse_uuid(payload.document_id, "document_id"),
            version_id=parse_uuid(payload.version_id, "version_id"),
            media_type=payload.media_type,
            status=TaskStatus.queued,
            provider=provider,
            external_task_id=external_task_id,
            result_url=None,
            aspect_ratio=payload.aspect_ratio,
            duration_seconds=payload.duration_seconds,
            style_hint=payload.style_hint,
        )
        self._db.add(task)
        self._db.flush()
        return MediaTaskResponse.model_validate(task)

    def get_task(self, task_id: str) -> MediaTaskResponse:
        statement = select(MediaTask).where(MediaTask.id == parse_uuid(task_id, "task_id"))
        task = self._db.scalar(statement)
        if task is None:
            raise NotFoundError("Media task not found.")
        return MediaTaskResponse.model_validate(task)

    def get_generation_source(self, document_id: str, version_id: str) -> MediaGenerationSource:
        statement = (
            select(ScriptVersion)
            .options(
                selectinload(ScriptVersion.document)
                .selectinload(ScriptDocument.company)
                .selectinload(Company.assets)
            )
            .where(
                ScriptVersion.document_id == parse_uuid(document_id, "document_id"),
                ScriptVersion.id == parse_uuid(version_id, "version_id"),
            )
        )
        version = self._db.scalar(statement)
        if version is None:
            raise NotFoundError("Script version not found for document.")
        company_assets = version.document.company.assets if version.document and version.document.company else []
        return MediaGenerationSource(
            document_id=document_id,
            version_id=version_id,
            title=version.title,
            hook=version.hook,
            script_content=version.script_content,
            call_to_action=version.call_to_action,
            visual_suggestion=version.visual_suggestion,
            company_assets=[
                MediaGenerationSource.CompanyAssetPromptReference(
                    asset_type=asset.asset_type,
                    original_filename=asset.original_filename,
                    public_path=f"/uploads/{asset.storage_path}",
                )
                for asset in company_assets
            ],
        )

    def sync_task_status(
        self,
        task_id: str,
        *,
        status: TaskStatus,
        result_url: str | None,
        error_message: str | None,
    ) -> MediaTaskResponse:
        statement = select(MediaTask).where(MediaTask.id == parse_uuid(task_id, "task_id"))
        task = self._db.scalar(statement)
        if task is None:
            raise NotFoundError("Media task not found.")

        task.status = status
        task.result_url = result_url or task.result_url
        task.error_message = error_message
        self._db.flush()
        return MediaTaskResponse.model_validate(task)

    def _ensure_version(self, document_id: str, version_id: str) -> None:
        statement = select(ScriptVersion.id).where(
            ScriptVersion.document_id == parse_uuid(document_id, "document_id"),
            ScriptVersion.id == parse_uuid(version_id, "version_id"),
        )
        version = self._db.scalar(statement)
        if version is None:
            raise NotFoundError("Script version not found for document.")
