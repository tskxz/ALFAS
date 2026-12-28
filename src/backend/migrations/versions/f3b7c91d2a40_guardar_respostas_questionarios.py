"""guardar respostas dos questionários

Revision ID: f3b7c91d2a40
Revises: e3a8c14d7b52
Create Date: 2026-12-28

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql


revision = "f3b7c91d2a40"
down_revision = "e3a8c14d7b52"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "quiz_user_answers",
        sa.Column("id", mysql.BIGINT(unsigned=True), autoincrement=True, nullable=False),
        sa.Column("quiz_user_id", mysql.BIGINT(unsigned=True), nullable=False),
        sa.Column("question_id", mysql.BIGINT(unsigned=True), nullable=False),
        sa.Column("answer_id", mysql.BIGINT(unsigned=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["answer_id"],
            ["answers.id"],
            name=op.f("fk_quiz_user_answers_answer_id_answers"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["question_id"],
            ["questions.id"],
            name=op.f("fk_quiz_user_answers_question_id_questions"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["quiz_user_id"],
            ["quiz_user.id"],
            name=op.f("fk_quiz_user_answers_quiz_user_id_quiz_user"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_quiz_user_answers")),
        sa.UniqueConstraint(
            "quiz_user_id",
            "question_id",
            name=op.f("uq_quiz_user_answers_attempt_question"),
        ),
    )


def downgrade():
    op.drop_table("quiz_user_answers")
