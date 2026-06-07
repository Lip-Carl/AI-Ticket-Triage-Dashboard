"""advanced workflow tables

Revision ID: 20260607_0002
Revises: 20260607_0001
Create Date: 2026-06-07
"""
from alembic import op
import sqlalchemy as sa

revision = "20260607_0002"
down_revision = "20260607_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "import_batches",
        sa.Column("batch_id", sa.String(length=64), nullable=False),
        sa.Column("idempotency_key", sa.String(length=120), nullable=True),
        sa.Column("filename", sa.String(length=240), nullable=False),
        sa.Column("dry_run", sa.Boolean(), nullable=False),
        sa.Column("total_rows", sa.Integer(), nullable=False),
        sa.Column("valid_rows", sa.Integer(), nullable=False),
        sa.Column("imported_count", sa.Integer(), nullable=False),
        sa.Column("skipped_count", sa.Integer(), nullable=False),
        sa.Column("error_count", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("batch_id"),
    )
    op.create_index(op.f("ix_import_batches_batch_id"), "import_batches", ["batch_id"], unique=False)
    op.create_index(op.f("ix_import_batches_created_at"), "import_batches", ["created_at"], unique=False)
    op.create_index(op.f("ix_import_batches_dry_run"), "import_batches", ["dry_run"], unique=False)
    op.create_index(op.f("ix_import_batches_idempotency_key"), "import_batches", ["idempotency_key"], unique=True)

    op.create_table(
        "prompt_experiments",
        sa.Column("experiment_id", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("baseline_prompt_version", sa.String(length=40), nullable=False),
        sa.Column("candidate_prompt_version", sa.String(length=40), nullable=False),
        sa.Column("sample_size", sa.Integer(), nullable=False),
        sa.Column("baseline_category_accuracy", sa.Float(), nullable=False),
        sa.Column("candidate_category_accuracy", sa.Float(), nullable=False),
        sa.Column("baseline_priority_accuracy", sa.Float(), nullable=False),
        sa.Column("candidate_priority_accuracy", sa.Float(), nullable=False),
        sa.Column("baseline_avg_confidence", sa.Float(), nullable=False),
        sa.Column("candidate_avg_confidence", sa.Float(), nullable=False),
        sa.Column("baseline_token_estimate", sa.Integer(), nullable=False),
        sa.Column("candidate_token_estimate", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("experiment_id"),
    )
    op.create_index(op.f("ix_prompt_experiments_created_at"), "prompt_experiments", ["created_at"], unique=False)
    op.create_index(op.f("ix_prompt_experiments_experiment_id"), "prompt_experiments", ["experiment_id"], unique=False)

    op.create_table(
        "triage_jobs",
        sa.Column("job_id", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("mode", sa.String(length=24), nullable=False),
        sa.Column("model", sa.String(length=120), nullable=False),
        sa.Column("prompt_version", sa.String(length=40), nullable=False),
        sa.Column("total_count", sa.Integer(), nullable=False),
        sa.Column("processed_count", sa.Integer(), nullable=False),
        sa.Column("failed_count", sa.Integer(), nullable=False),
        sa.Column("cancel_requested", sa.Boolean(), nullable=False),
        sa.Column("retry_of_job_id", sa.String(length=64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("job_id"),
    )
    op.create_index(op.f("ix_triage_jobs_cancel_requested"), "triage_jobs", ["cancel_requested"], unique=False)
    op.create_index(op.f("ix_triage_jobs_created_at"), "triage_jobs", ["created_at"], unique=False)
    op.create_index(op.f("ix_triage_jobs_job_id"), "triage_jobs", ["job_id"], unique=False)
    op.create_index(op.f("ix_triage_jobs_status"), "triage_jobs", ["status"], unique=False)

    op.create_table(
        "triage_job_tickets",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("job_id", sa.String(length=64), nullable=False),
        sa.Column("ticket_id", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("failure_reason", sa.Text(), nullable=True),
        sa.Column("retry_count", sa.Integer(), nullable=False),
        sa.Column("latency_ms", sa.Integer(), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_triage_job_tickets_job_id"), "triage_job_tickets", ["job_id"], unique=False)
    op.create_index(op.f("ix_triage_job_tickets_status"), "triage_job_tickets", ["status"], unique=False)
    op.create_index(op.f("ix_triage_job_tickets_ticket_id"), "triage_job_tickets", ["ticket_id"], unique=False)


def downgrade() -> None:
    op.drop_table("triage_job_tickets")
    op.drop_table("triage_jobs")
    op.drop_table("prompt_experiments")
    op.drop_table("import_batches")
