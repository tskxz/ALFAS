"""Corrigir nome do hash nos pedidos de consentimento parental."""

from alembic import op
import sqlalchemy as sa


revision = "d84e2a6f1c53"
down_revision = "c2f811e9a671"
branch_labels = None
depends_on = None


def upgrade():
    columns = {
        column["name"]: column
        for column in sa.inspect(op.get_bind()).get_columns(
            "parental_consent_requests"
        )
    }
    if "code_hash" not in columns and "token_hash" in columns:
        with op.batch_alter_table("parental_consent_requests") as batch_op:
            batch_op.alter_column(
                "token_hash",
                existing_type=sa.String(length=64),
                existing_nullable=columns["token_hash"]["nullable"],
                new_column_name="code_hash",
            )
    elif "code_hash" not in columns:
        raise RuntimeError(
            "Não foi encontrado o hash do pedido de consentimento parental."
        )


def downgrade():
    columns = {
        column["name"]: column
        for column in sa.inspect(op.get_bind()).get_columns(
            "parental_consent_requests"
        )
    }
    if "token_hash" not in columns and "code_hash" in columns:
        with op.batch_alter_table("parental_consent_requests") as batch_op:
            batch_op.alter_column(
                "code_hash",
                existing_type=sa.String(length=64),
                existing_nullable=columns["code_hash"]["nullable"],
                new_column_name="token_hash",
            )
