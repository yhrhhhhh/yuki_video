from __future__ import annotations

import uuid

from sqlalchemy import ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class ScriptDocument(TimestampMixin, Base):
    __tablename__ = "script_documents"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="RESTRICT"),
        nullable=False,
    )
    source_candidate_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("script_candidates.id", ondelete="SET NULL"),
        nullable=True,
    )

    company = relationship("Company", back_populates="script_documents")
    source_candidate = relationship("ScriptCandidate", back_populates="document")
    versions = relationship("ScriptVersion", back_populates="document", cascade="all, delete-orphan")
    media_tasks = relationship("MediaTask", back_populates="document", cascade="all, delete-orphan")
