"""Criar pedidos de consentimento parental."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql


revision = "b6d2f91a7c44"
down_revision = "a7f4d28c91b0"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "parental_consent_requests",
        sa.Column("id", mysql.BIGINT(unsigned=True), autoincrement=True, nullable=False),
        sa.Column("user_id", mysql.BIGINT(unsigned=True), nullable=False),
        sa.Column("guardian_name", sa.String(length=255), nullable=False),
        sa.Column("guardian_email", sa.String(length=255), nullable=False),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("expires_at", sa.DateTime(), nullable=False),
        sa.Column("responded_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_parental_consent_requests_user_id_users"),
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_parental_consent_requests")),
        sa.UniqueConstraint(
            "token_hash",
            name=op.f("uq_parental_consent_requests_token_hash"),
        ),
    )
    op.create_index(
        op.f("ix_parental_consent_requests_token_hash"),
        "parental_consent_requests",
        ["token_hash"],
        unique=False,
    )
    op.create_index(
        op.f("ix_parental_consent_requests_user_id"),
        "parental_consent_requests",
        ["user_id"],
        unique=False,
    )


def downgrade():
    op.drop_index(
        op.f("ix_parental_consent_requests_user_id"),
        table_name="parental_consent_requests",
    )
    op.drop_index(
        op.f("ix_parental_consent_requests_token_hash"),
        table_name="parental_consent_requests",
    )
    op.drop_table("parental_consent_requests")
