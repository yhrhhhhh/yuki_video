from fastapi import APIRouter, Depends, File, Request, Response, UploadFile, status

from app.schemas.company import CompanyAssetResponse, CompanyListResponse, CompanyProfile, CreateCompanyRequest, UpdateCompanyRequest
from app.services.company_service import CompanyService, get_company_service

router = APIRouter()


def _serialize_asset(asset: CompanyAssetResponse, request: Request) -> CompanyAssetResponse:
    return asset.model_copy(
        update={
            "file_url": str(request.url_for("uploaded-assets", path=asset.storage_path).path),
        }
    )


def _serialize_company(profile: CompanyProfile, request: Request) -> CompanyProfile:
    return profile.model_copy(update={"assets": [_serialize_asset(asset, request) for asset in profile.assets]})


@router.post(
    "",
    response_model=CompanyProfile,
    status_code=status.HTTP_201_CREATED,
    summary="Create a company profile",
)
def create_company(
    request: Request,
    payload: CreateCompanyRequest,
    service: CompanyService = Depends(get_company_service),
) -> CompanyProfile:
    return _serialize_company(service.create_company(payload), request)


@router.get("", response_model=CompanyListResponse, summary="List companies")
def list_companies(
    service: CompanyService = Depends(get_company_service),
) -> CompanyListResponse:
    companies = service.list_companies()
    return CompanyListResponse(items=companies)


@router.get(
    "/{company_id}",
    response_model=CompanyProfile,
    summary="Get company profile",
)
def get_company(
    company_id: str,
    request: Request,
    service: CompanyService = Depends(get_company_service),
) -> CompanyProfile:
    return _serialize_company(service.get_company_profile(company_id), request)


@router.put(
    "/{company_id}",
    response_model=CompanyProfile,
    summary="Update company profile",
)
def update_company(
    company_id: str,
    request: Request,
    payload: UpdateCompanyRequest,
    service: CompanyService = Depends(get_company_service),
) -> CompanyProfile:
    return _serialize_company(service.update_company(company_id, payload), request)


@router.delete(
    "/{company_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete company profile",
    response_class=Response,
)
def delete_company(
    company_id: str,
    service: CompanyService = Depends(get_company_service),
) -> Response:
    service.delete_company(company_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/{company_id}/assets",
    response_model=CompanyProfile,
    summary="Upload company assets",
)
def upload_company_assets(
    company_id: str,
    request: Request,
    files: list[UploadFile] = File(...),
    service: CompanyService = Depends(get_company_service),
) -> CompanyProfile:
    return _serialize_company(service.upload_company_assets(company_id, files), request)


@router.delete(
    "/{company_id}/assets/{asset_id}",
    response_model=CompanyProfile,
    summary="Delete company asset",
)
def delete_company_asset(
    company_id: str,
    asset_id: str,
    request: Request,
    service: CompanyService = Depends(get_company_service),
) -> CompanyProfile:
    return _serialize_company(service.delete_company_asset(company_id, asset_id), request)
