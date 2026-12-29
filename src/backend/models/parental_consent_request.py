from db import db


class ParentalConsentRequest(db.Model):
    __tablename__ = "parental_consent_requests"

    id = db.Column(
        db.BigInteger().with_variant(db.Integer, "sqlite"),
        primary_key=True,
        autoincrement=True,
    )
    user_id = db.Column(
        db.BigInteger().with_variant(db.Integer, "sqlite"),
        db.ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )
    guardian_name = db.Column(db.String(255), nullable=False)
    guardian_email = db.Column(db.String(255), nullable=False)
    code_hash = db.Column(db.String(64), nullable=True, unique=True, index=True)
    status = db.Column(db.String(20), nullable=False, default="pendente")
    expires_at = db.Column(db.DateTime, nullable=False)
    code_expires_at = db.Column(db.DateTime, nullable=True)
    code_sent_at = db.Column(db.DateTime, nullable=True)
    failed_attempts = db.Column(db.Integer, nullable=False, default=0, server_default="0")
    resend_count = db.Column(db.Integer, nullable=False, default=0, server_default="0")
    responded_at = db.Column(db.DateTime, nullable=True)
