"""Initial schema"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "20260407_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    media_type = postgresql.ENUM("image", "video", name="media_type", create_type=False)
    task_status = postgresql.ENUM(
        "pending",
        "queued",
        "running",
        "succeeded",
        "failed",
        "canceled",
        name="task_status",
        create_type=False,
    )
    media_type.create(op.get_bind(), checkfirst=True)
    task_status.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "companies",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("industry", sa.String(length=120), nullable=False),
        sa.Column("brand_tone", sa.String(length=255), nullable=False),
        sa.Column("target_audience", sa.String(length=255), nullable=False),
        sa.Column("brand_positioning", sa.Text(), nullable=True),
        sa.Column("product_selling_points", sa.Text(), nullable=True),
        sa.Column("prohibited_terms", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_companies")),
        sa.UniqueConstraint("name", name=op.f("uq_companies_name")),
    )

    op.create_table(
        "script_requests",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("company_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("idea", sa.Text(), nullable=False),
        sa.Column("platform", sa.String(length=100), nullable=True),
        sa.Column("duration_seconds", sa.Integer(), nullable=True),
        sa.Column("media_goal", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], name=op.f("fk_script_requests_company_id_companies"), ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_script_requests")),
    )

    op.create_table(
        "script_batches",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("request_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("batch_index", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["request_id"], ["script_requests.id"], name=op.f("fk_script_batches_request_id_script_requests"), ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_script_batches")),
    )

    op.create_table(
        "script_candidates",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("batch_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("sequence_number", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("hook", sa.String(length=500), nullable=False),
        sa.Column("tone", sa.String(length=120), nullable=False),
        sa.Column("target_audience", sa.String(length=255), nullable=False),
        sa.Column("script_content", sa.Text(), nullable=False),
        sa.Column("call_to_action", sa.String(length=500), nullable=False),
        sa.Column("visual_suggestion", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["batch_id"], ["script_batches.id"], name=op.f("fk_script_candidates_batch_id_script_batches"), ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_script_candidates")),
    )

    op.create_table(
        "script_documents",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("company_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("source_candidate_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], name=op.f("fk_script_documents_company_id_companies"), ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["source_candidate_id"],
            ["script_candidates.id"],
            name=op.f("fk_script_documents_source_candidate_id_script_candidates"),
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_script_documents")),
    )

    op.create_table(
        "script_versions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("document_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("version_number", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("hook", sa.String(length=500), nullable=False),
        sa.Column("script_content", sa.Text(), nullable=False),
        sa.Column("call_to_action", sa.String(length=500), nullable=False),
        sa.Column("visual_suggestion", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["document_id"], ["script_documents.id"], name=op.f("fk_script_versions_document_id_script_documents"), ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_script_versions")),
        sa.UniqueConstraint("document_id", "version_number", name=op.f("uq_script_versions_document_id")),
    )

    op.create_table(
        "media_tasks",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("document_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("version_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("media_type", media_type, nullable=False),
        sa.Column("status", task_status, nullable=False),
        sa.Column("provider", sa.String(length=50), nullable=False),
        sa.Column("external_task_id", sa.String(length=120), nullable=True),
        sa.Column("result_url", sa.String(length=1000), nullable=True),
        sa.Column("aspect_ratio", sa.String(length=20), nullable=False),
        sa.Column("duration_seconds", sa.Integer(), nullable=True),
        sa.Column("style_hint", sa.Text(), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["document_id"], ["script_documents.id"], name=op.f("fk_media_tasks_document_id_script_documents"), ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["version_id"], ["script_versions.id"], name=op.f("fk_media_tasks_version_id_script_versions"), ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_media_tasks")),
    )


def downgrade() -> None:
    op.drop_table("media_tasks")
    op.drop_table("script_versions")
    op.drop_table("script_documents")
    op.drop_table("script_candidates")
    op.drop_table("script_batches")
    op.drop_table("script_requests")
    op.drop_table("companies")

    sa.Enum(name="task_status").drop(op.get_bind(), checkfirst=True)
    sa.Enum(name="media_type").drop(op.get_bind(), checkfirst=True)
