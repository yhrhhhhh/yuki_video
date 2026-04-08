from __future__ import annotations

import uuid

from sqlalchemy import Enum, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.domain.enums import MediaType, TaskStatus
from app.models.base import Base, TimestampMixin


class MediaTask(TimestampMixin, Base):
    __tablename__ = "media_tasks"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("script_documents.id", ondelete="CASCADE"),
        nullable=False,
    )
    version_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("script_versions.id", ondelete="RESTRICT"),
        nullable=False,
    )
    media_type: Mapped[MediaType] = mapped_column(Enum(MediaType, name="media_type"), nullable=False)
    status: Mapped[TaskStatus] = mapped_column(
        Enum(TaskStatus, name="task_status"),
        nullable=False,
        default=TaskStatus.pending,
    )
    provider: Mapped[str] = mapped_column(String(50), nullable=False)
    external_task_id: Mapped[str | None] = mapped_column(String(120), nullable=True)
    result_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    aspect_ratio: Mapped[str] = mapped_column(String(20), nullable=False)
    duration_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    style_hint: Mapped[str | None] = mapped_column(Text, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    document = relationship("ScriptDocument", back_populates="media_tasks")
    version = relationship("ScriptVersion", back_populates="media_tasks")
