from pydantic import BaseModel, Field, field_validator

from app.schemas.base import ORMResponseModel
from app.domain.enums import MediaType


class CompanyAssetResponse(ORMResponseModel):
    id: str
    asset_type: MediaType
    original_filename: str
    storage_path: str
    file_url: str | None = None


class CompanySummary(ORMResponseModel):
    id: str
    name: str
    industry: str
    brand_tone: str
    target_audience: str


class CompanyProfile(ORMResponseModel):
    id: str
    name: str
    industry: str
    brand_tone: str
    target_audience: str
    brand_positioning: str | None = None
    product_selling_points: str | None = None
    prohibited_terms: str | None = None
    assets: list[CompanyAssetResponse] = Field(default_factory=list)


class CompanyMutationRequest(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    industry: str = Field(min_length=2, max_length=120)
    brand_tone: str = Field(min_length=2, max_length=255)
    target_audience: str = Field(min_length=2, max_length=255)
    brand_positioning: str | None = Field(default=None, max_length=5000)
    product_selling_points: str | None = Field(default=None, max_length=5000)
    prohibited_terms: str | None = Field(default=None, max_length=5000)

    @field_validator(
        "name",
        "industry",
        "brand_tone",
        "target_audience",
        "brand_positioning",
        "product_selling_points",
        "prohibited_terms",
        mode="before",
    )
    @classmethod
    def strip_text(cls, value: str | None) -> str | None:
        if not isinstance(value, str):
            return value
        normalized = value.strip()
        return normalized or None


class CreateCompanyRequest(CompanyMutationRequest):
    pass


class UpdateCompanyRequest(CompanyMutationRequest):
    pass


class CompanyListResponse(BaseModel):
    items: list[CompanySummary]
