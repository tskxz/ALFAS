"""Adicionar campos de código de consentimento parental."""

from alembic import op
import sqlalchemy as sa


revision = "c2f811e9a671"
down_revision = "b6d2f91a7c44"
branch_labels = None
depends_on = None


def _rename_hash_column(old_name, new_name):
    columns = {
        column["name"]: column
        for column in sa.inspect(op.get_bind()).get_columns(
            "parental_consent_requests"
        )
    }
    if new_name in columns:
        return
    if old_name not in columns:
        raise RuntimeError(
            f"Coluna {old_name} ou {new_name} não encontrada em parental_consent_requests."
        )

    with op.batch_alter_table("parental_consent_requests") as batch_op:
        batch_op.alter_column(
            old_name,
            existing_type=sa.String(length=64),
            existing_nullable=columns[old_name]["nullable"],
            new_column_name=new_name,
        )


def upgrade():
    _rename_hash_column("token_hash", "code_hash")
    op.add_column(
        "parental_consent_requests",
        sa.Column("code_expires_at", sa.DateTime(), nullable=True),
    )
    op.add_column(
        "parental_consent_requests",
        sa.Column("code_sent_at", sa.DateTime(), nullable=True),
    )
    op.add_column(
        "parental_consent_requests",
        sa.Column(
            "failed_attempts",
            sa.Integer(),
            server_default="0",
            nullable=False,
        ),
    )
    op.add_column(
        "parental_consent_requests",
        sa.Column(
            "resend_count",
            sa.Integer(),
            server_default="0",
            nullable=False,
        ),
    )


def downgrade():
    op.drop_column("parental_consent_requests", "resend_count")
    op.drop_column("parental_consent_requests", "failed_attempts")
    op.drop_column("parental_consent_requests", "code_sent_at")
    op.drop_column("parental_consent_requests", "code_expires_at")
    _rename_hash_column("code_hash", "token_hash")
