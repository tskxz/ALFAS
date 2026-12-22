"""Impedir associações duplicadas entre utilizadores e recursos."""

from alembic import op


revision = "e3a8c14d7b52"
down_revision = "d84e2a6f1c53"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        """
        UPDATE resource_user AS duplicate_row
        JOIN (
            SELECT user_id, resource_id, MAX(favorite) AS favorite
            FROM resource_user
            GROUP BY user_id, resource_id
        ) AS grouped
          ON grouped.user_id = duplicate_row.user_id
         AND grouped.resource_id = duplicate_row.resource_id
        SET duplicate_row.favorite = grouped.favorite
        """
    )
    op.execute(
        """
        DELETE duplicate_row
        FROM resource_user AS duplicate_row
        JOIN resource_user AS keep_row
          ON keep_row.user_id = duplicate_row.user_id
         AND keep_row.resource_id = duplicate_row.resource_id
         AND keep_row.id < duplicate_row.id
        """
    )
    op.create_unique_constraint(
        "uq_resource_user_user_resource",
        "resource_user",
        ["user_id", "resource_id"],
    )


def downgrade():
    op.drop_constraint(
        "uq_resource_user_user_resource",
        "resource_user",
        type_="unique",
    )
