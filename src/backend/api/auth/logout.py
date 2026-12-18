from datetime import datetime, timezone

from flask import Blueprint, current_app, g, jsonify
from sqlalchemy.exc import SQLAlchemyError

from api.auth.authorization import token_required
from db import db
from models import RevokedToken


logout_bp = Blueprint("logout", __name__)


@logout_bp.post("/logout")
@token_required
def logout():
    now = int(datetime.now(timezone.utc).timestamp())

    try:
        db.session.query(RevokedToken).filter(
            RevokedToken.expires_at <= now
        ).delete(synchronize_session=False)
        db.session.add(
            RevokedToken(
                token_hash=g.authenticated_token_hash,
                expires_at=g.authenticated_token_expires_at,
            )
        )
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Erro ao revogar o token de autenticação.")
        return jsonify({"error": "Não foi possível terminar a sessão."}), 500

    return jsonify({"message": "Sessão terminada."}), 200