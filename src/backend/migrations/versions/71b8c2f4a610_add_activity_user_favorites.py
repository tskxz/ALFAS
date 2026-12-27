"""Adicionar favoritos de atividades."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql


revision = "71b8c2f4a610"
down_revision = "e3a8c14d7b52"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "activity_user",
        sa.Column("id", mysql.BIGINT(unsigned=True), autoincrement=True, nullable=False),
        sa.Column("user_id", mysql.BIGINT(unsigned=True), nullable=False),
        sa.Column("activity_id", mysql.BIGINT(unsigned=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["activity_id"],
            ["activities.id"],
            name="fk_activity_user_activity_id_activities",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name="fk_activity_user_user_id_users",
            onupdate="CASCADE",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_activity_user"),
        sa.UniqueConstraint(
            "user_id",
            "activity_id",
            name="uq_activity_user_user_activity",
        ),
    )


def downgrade():
    op.drop_table("activity_user")
