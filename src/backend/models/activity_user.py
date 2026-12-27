from db import db
from sqlalchemy.dialects.mysql import BIGINT


class ActivityUser(db.Model):
    __tablename__ = "activity_user"
    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "activity_id",
            name="uq_activity_user_user_activity",
        ),
    )

    id = db.Column(
        BIGINT(unsigned=True).with_variant(db.Integer, "sqlite"),
        primary_key=True,
        autoincrement=True,
    )
    user_id = db.Column(
        BIGINT(unsigned=True),
        db.ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
    )
    activity_id = db.Column(
        BIGINT(unsigned=True),
        db.ForeignKey("activities.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
    )
