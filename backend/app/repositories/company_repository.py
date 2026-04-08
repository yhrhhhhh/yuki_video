from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.identifiers import parse_uuid
from app.core.exceptions import BadRequestError, NotFoundError
from app.domain.enums import MediaType
from app.models.company import Company
from app.models.company_asset import CompanyAsset
from app.schemas.company import (
    CompanyAssetResponse,
    CompanyProfile,
    CompanySummary,
    CreateCompanyRequest,
    UpdateCompanyRequest,
)


@dataclass
class StoredCompanyAsset:
    asset_type: MediaType
    original_filename: str
    storage_path: str


class CompanyRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def list_companies(self) -> list[CompanySummary]:
        statement = select(Company).order_by(Company.created_at.desc())
        companies = self._db.scalars(statement).all()
        return [CompanySummary.model_validate(item) for item in companies]

    def create_company(self, payload: CreateCompanyRequest) -> CompanyProfile:
        self._ensure_company_name_available(payload.name)

        company = Company(
            name=payload.name,
            industry=payload.industry,
            brand_tone=payload.brand_tone,
            target_audience=payload.target_audience,
            brand_positioning=payload.brand_positioning,
            product_selling_points=payload.product_selling_points,
            prohibited_terms=payload.prohibited_terms,
        )
        self._db.add(company)
        self._db.flush()
        self._db.refresh(company)
        return self._build_company_profile(company)

    def update_company(self, company_id: str, payload: UpdateCompanyRequest) -> CompanyProfile:
        company = self._get_company_model(company_id, with_assets=True)
        self._ensure_company_name_available(payload.name, excluded_company_id=company.id)

        company.name = payload.name
        company.industry = payload.industry
        company.brand_tone = payload.brand_tone
        company.target_audience = payload.target_audience
        company.brand_positioning = payload.brand_positioning
        company.product_selling_points = payload.product_selling_points
        company.prohibited_terms = payload.prohibited_terms

        self._db.flush()
        self._db.refresh(company)
        return self._build_company_profile(company)

    def get_company_profile(self, company_id: str) -> CompanyProfile:
        company = self._get_company_model(company_id, with_assets=True)
        return self._build_company_profile(company)

    def delete_company(self, company_id: str) -> list[str]:
        company = self._get_company_model(company_id, with_assets=True)
        asset_paths = [asset.storage_path for asset in company.assets]
        self._db.delete(company)
        self._db.flush()
        return asset_paths

    def add_company_assets(
        self,
        company_id: str,
        assets: list[StoredCompanyAsset],
    ) -> CompanyProfile:
        company = self._get_company_model(company_id, with_assets=True)
        for item in assets:
            self._db.add(
                CompanyAsset(
                    company_id=company.id,
                    asset_type=item.asset_type,
                    original_filename=item.original_filename,
                    storage_path=item.storage_path,
                )
            )
        self._db.flush()
        self._db.refresh(company)
        return self.get_company_profile(company_id)

    def delete_company_asset(self, company_id: str, asset_id: str) -> tuple[CompanyProfile, str]:
        company = self._get_company_model(company_id, with_assets=True)
        asset_uuid = parse_uuid(asset_id, "asset_id")
        asset = next((item for item in company.assets if item.id == asset_uuid), None)
        if asset is None:
            raise NotFoundError("Company asset not found.")

        storage_path = asset.storage_path
        self._db.delete(asset)
        self._db.flush()
        self._db.expire(company, ["assets"])
        return self.get_company_profile(company_id), storage_path

    def _get_company_model(self, company_id: str, *, with_assets: bool) -> Company:
        statement = select(Company).where(Company.id == parse_uuid(company_id, "company_id"))
        if with_assets:
            statement = statement.options(selectinload(Company.assets))

        company = self._db.scalar(statement)
        if company is None:
            raise NotFoundError("Company not found.")
        return company

    def _ensure_company_name_available(
        self,
        name: str,
        excluded_company_id=None,
    ) -> None:
        statement = select(Company.id).where(Company.name == name)
        existing_company = self._db.scalar(statement)
        if existing_company is None:
            return
        if excluded_company_id is not None and existing_company == excluded_company_id:
            return
        raise BadRequestError("Company name already exists.")

    def _build_company_profile(self, company: Company) -> CompanyProfile:
        ordered_assets = sorted(company.assets, key=lambda item: item.created_at, reverse=True)
        return CompanyProfile(
            id=str(company.id),
            name=company.name,
            industry=company.industry,
            brand_tone=company.brand_tone,
            target_audience=company.target_audience,
            brand_positioning=company.brand_positioning,
            product_selling_points=company.product_selling_points,
            prohibited_terms=company.prohibited_terms,
            assets=[CompanyAssetResponse.model_validate(item) for item in ordered_assets],
        )
