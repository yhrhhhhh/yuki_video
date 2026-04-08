from pydantic import BaseModel, Field

from app.schemas.base import ORMResponseModel

from app.domain.enums import MediaType, TaskStatus


class CreateMediaTaskRequest(BaseModel):
    document_id: str
    version_id: str
    media_type: MediaType
    aspect_ratio: str = Field(default="16:9")
    duration_seconds: int | None = None
    style_hint: str | None = None


class MediaGenerationSource(BaseModel):
    class CompanyAssetPromptReference(BaseModel):
        asset_type: MediaType
        original_filename: str
        public_path: str

    document_id: str
    version_id: str
    title: str
    hook: str
    script_content: str
    call_to_action: str
    visual_suggestion: str
    company_assets: list[CompanyAssetPromptReference] = Field(default_factory=list)


class MediaTaskResponse(ORMResponseModel):
    id: str
    document_id: str
    version_id: str
    media_type: MediaType
    status: TaskStatus
    provider: str
    external_task_id: str | None = None
    result_url: str | None = None
    aspect_ratio: str
    duration_seconds: int | None = None
    style_hint: str | None = None
    error_message: str | None = None
