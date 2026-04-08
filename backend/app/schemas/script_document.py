from pydantic import BaseModel, Field

from app.schemas.base import ORMResponseModel


class CreateScriptDocumentRequest(BaseModel):
    candidate_id: str


class UpdateScriptVersionRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    hook: str = Field(min_length=1, max_length=500)
    script_content: str = Field(min_length=1, max_length=5000)
    call_to_action: str = Field(min_length=1, max_length=500)
    visual_suggestion: str = Field(min_length=1, max_length=1000)


class ScriptVersionResponse(ORMResponseModel):
    id: str
    version_number: int
    title: str
    hook: str
    script_content: str
    call_to_action: str
    visual_suggestion: str


class ScriptDocumentResponse(ORMResponseModel):
    id: str
    company_id: str
    candidate_id: str
    current_version: ScriptVersionResponse
    versions: list[ScriptVersionResponse] = []
