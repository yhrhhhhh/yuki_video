from pydantic import BaseModel, Field

from app.schemas.base import ORMResponseModel


class GenerateCandidatesRequest(BaseModel):
    company_id: str
    idea: str = Field(min_length=5, max_length=2000)
    platform: str | None = None
    duration_seconds: int | None = None
    media_goal: str | None = None


class RefreshCandidatesRequest(GenerateCandidatesRequest):
    request_id: str


class ScriptCandidate(ORMResponseModel):
    id: str
    title: str
    hook: str
    tone: str
    target_audience: str
    script_content: str
    call_to_action: str
    visual_suggestion: str


class GenerateCandidatesResponse(BaseModel):
    request_id: str
    batch_id: str
    items: list[ScriptCandidate]
