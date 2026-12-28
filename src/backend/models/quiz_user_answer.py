from db import db
from sqlalchemy.dialects.mysql import BIGINT


class QuizUserAnswer(db.Model):
    __tablename__ = "quiz_user_answers"
    __table_args__ = (
        db.UniqueConstraint(
            "quiz_user_id",
            "question_id",
            name="uq_quiz_user_answers_attempt_question",
        ),
    )

    id = db.Column(
        BIGINT(unsigned=True).with_variant(db.Integer, "sqlite"),
        primary_key=True,
        autoincrement=True,
    )
    quiz_user_id = db.Column(
        BIGINT(unsigned=True),
        db.ForeignKey("quiz_user.id", ondelete="CASCADE"),
        nullable=False,
    )
    question_id = db.Column(
        BIGINT(unsigned=True),
        db.ForeignKey("questions.id", ondelete="CASCADE"),
        nullable=False,
    )
    answer_id = db.Column(
        BIGINT(unsigned=True),
        db.ForeignKey("answers.id", ondelete="CASCADE"),
        nullable=False,
    )
