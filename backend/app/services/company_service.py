from pathlib import Path
import mimetypes
import os
import uuid

from fastapi import Depends
from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import BadRequestError
from app.db.session import get_db
from app.domain.enums import MediaType
from app.repositories.company_repository import CompanyRepository, StoredCompanyAsset
from app.schemas.company import CompanyProfile, CompanySummary, CreateCompanyRequest, UpdateCompanyRequest


class CompanyService:
    def __init__(self, repository: CompanyRepository, db: Session) -> None:
        self._repository = repository
        self._db = db

    def list_companies(self) -> list[CompanySummary]:
        return self._repository.list_companies()

    def create_company(self, payload: CreateCompanyRequest) -> CompanyProfile:
        try:
            company = self._repository.create_company(payload)
            self._db.commit()
        except Exception:
            self._db.rollback()
            raise
        return company

    def get_company_profile(self, company_id: str) -> CompanyProfile:
        return self._repository.get_company_profile(company_id)

    def update_company(self, company_id: str, payload: UpdateCompanyRequest) -> CompanyProfile:
        try:
            company = self._repository.update_company(company_id, payload)
            self._db.commit()
        except Exception:
            self._db.rollback()
            raise
        return company

    def delete_company(self, company_id: str) -> None:
        try:
            asset_paths = self._repository.delete_company(company_id)
            self._db.commit()
        except Exception:
            self._db.rollback()
            raise
        self._delete_files(asset_paths)

    def upload_company_assets(self, company_id: str, files: list[UploadFile]) -> CompanyProfile:
        if not files:
            raise BadRequestError("No files provided.")

        saved_assets: list[StoredCompanyAsset] = []
        saved_paths: list[str] = []
        try:
            for file in files:
                saved_asset = self._save_upload(company_id, file)
                saved_assets.append(saved_asset)
                saved_paths.append(saved_asset.storage_path)

            company = self._repository.add_company_assets(company_id, saved_assets)
            self._db.commit()
        except Exception:
            self._db.rollback()
            self._delete_files(saved_paths)
            raise
        return company

    def delete_company_asset(self, company_id: str, asset_id: str) -> CompanyProfile:
        try:
            company, storage_path = self._repository.delete_company_asset(company_id, asset_id)
            self._db.commit()
        except Exception:
            self._db.rollback()
            raise
        self._delete_files([storage_path])
        return company

    def _save_upload(self, company_id: str, file: UploadFile) -> StoredCompanyAsset:
        asset_type = self._resolve_asset_type(file)
        suffix = Path(file.filename or "").suffix or mimetypes.guess_extension(file.content_type or "") or ""
        relative_dir = Path("company-assets") / company_id
        filename = f"{uuid.uuid4().hex}{suffix.lower()}"
        relative_path = relative_dir / filename
        absolute_path = Path(settings.uploads_dir) / relative_path
        absolute_path.parent.mkdir(parents=True, exist_ok=True)

        with absolute_path.open("wb") as output:
            output.write(file.file.read())

        return StoredCompanyAsset(
            asset_type=asset_type.value,
            original_filename=file.filename or filename,
            storage_path=relative_path.as_posix(),
        )

    def _resolve_asset_type(self, file: UploadFile) -> MediaType:
        content_type = file.content_type or ""
        if content_type.startswith("image/"):
            return MediaType.image
        if content_type.startswith("video/"):
            return MediaType.video

        guessed_type, _ = mimetypes.guess_type(file.filename or "")
        if guessed_type and guessed_type.startswith("image/"):
            return MediaType.image
        if guessed_type and guessed_type.startswith("video/"):
            return MediaType.video

        raise BadRequestError("Only image and video files are supported.")

    def _delete_files(self, storage_paths: list[str]) -> None:
        for relative_path in storage_paths:
            absolute_path = Path(settings.uploads_dir) / relative_path
            try:
                os.remove(absolute_path)
            except FileNotFoundError:
                continue


def get_company_service(db: Session = Depends(get_db)) -> CompanyService:
    return CompanyService(repository=CompanyRepository(db=db), db=db)
