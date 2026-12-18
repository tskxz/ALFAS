from db import db


class RevokedToken(db.Model):
    __tablename__ = "revoked_tokens"

    token_hash = db.Column(db.String(64), primary_key=True)
    expires_at = db.Column(db.BigInteger, nullable=False, index=True)
