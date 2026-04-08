from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.integrations.media.jimeng_client import JimengClient, get_jimeng_client
from app.repositories.media_task_repository import MediaTaskRepository
from app.schemas.media_task import CreateMediaTaskRequest, MediaTaskResponse


class MediaTaskService:
    def __init__(
        self,
        repository: MediaTaskRepository,
        jimeng_client: JimengClient,
        db: Session,
    ) -> None:
        self._repository = repository
        self._jimeng_client = jimeng_client
        self._db = db

    def create_task(self, payload: CreateMediaTaskRequest) -> MediaTaskResponse:
        try:
            source = self._repository.get_generation_source(payload.document_id, payload.version_id)
            external_task_id = self._jimeng_client.submit_generation(payload, source)
            task = self._repository.create_task(
                payload=payload,
                provider="jimeng",
                external_task_id=external_task_id,
            )
            self._db.commit()
        except Exception:
            self._db.rollback()
            raise
        return task

    def get_task(self, task_id: str) -> MediaTaskResponse:
        task = self._repository.get_task(task_id)
        if not task.external_task_id:
            return task

        provider_status = self._jimeng_client.query_generation(task.external_task_id, task.media_type)
        try:
            synced_task = self._repository.sync_task_status(
                task.id,
                status=provider_status["status"],
                result_url=provider_status["result_url"],
                error_message=provider_status["error_message"],
            )
            self._db.commit()
        except Exception:
            self._db.rollback()
            raise
        return synced_task


def get_media_task_service(db: Session = Depends(get_db)) -> MediaTaskService:
    return MediaTaskService(
        repository=MediaTaskRepository(db=db),
        jimeng_client=get_jimeng_client(),
        db=db,
    )
