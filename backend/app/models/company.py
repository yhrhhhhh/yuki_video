from __future__ import annotations

import uuid

from sqlalchemy import String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Company(TimestampMixin, Base):
    __tablename__ = "companies"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)
    industry: Mapped[str] = mapped_column(String(120), nullable=False)
    brand_tone: Mapped[str] = mapped_column(String(255), nullable=False)
    target_audience: Mapped[str] = mapped_column(String(255), nullable=False)
    brand_positioning: Mapped[str | None] = mapped_column(Text, nullable=True)
    product_selling_points: Mapped[str | None] = mapped_column(Text, nullable=True)
    prohibited_terms: Mapped[str | None] = mapped_column(Text, nullable=True)

    assets = relationship("CompanyAsset", back_populates="company", cascade="all, delete-orphan")
    script_requests = relationship("ScriptRequest", back_populates="company", cascade="all, delete-orphan")
    script_documents = relationship("ScriptDocument", back_populates="company", cascade="all, delete-orphan")
