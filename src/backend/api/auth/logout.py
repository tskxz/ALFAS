from atexit import register
from datetime import datetime, timezone

from apscheduler.schedulers.background import BackgroundScheduler
from flask import Blueprint, current_app, g, jsonify
from sqlalchemy.exc import SQLAlchemyError

from api.auth.authorization import token_required
from db import db
from models import RevokedToken


logout_bp = Blueprint("logout", __name__)
TOKEN_CLEANUP_INTERVAL_SECONDS = 60
TOKEN_CLEANUP_SCHEDULER_KEY = "revoked_token_cleanup_scheduler"


def cleanup_expired_revocations(app):
    with app.app_context():
        now = int(datetime.now(timezone.utc).timestamp())
        try:
            deleted = db.session.query(RevokedToken).filter(
                RevokedToken.expires_at <= now
            ).delete(synchronize_session=False)
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Erro ao remover tokens revogados expirados.")
            raise

        return deleted


def start_token_cleanup_scheduler(app, interval_seconds=TOKEN_CLEANUP_INTERVAL_SECONDS):
    existing_scheduler = app.extensions.get(TOKEN_CLEANUP_SCHEDULER_KEY)
    if existing_scheduler:
        return existing_scheduler

    scheduler = BackgroundScheduler(timezone=timezone.utc, daemon=True)
    scheduler.add_job(
        cleanup_expired_revocations,
        trigger="interval",
        seconds=interval_seconds,
        id="cleanup_expired_revocations",
        args=[app],
        max_instances=1,
        coalesce=True,
    )
    scheduler.start()
    app.extensions[TOKEN_CLEANUP_SCHEDULER_KEY] = scheduler

    def shutdown_scheduler():
        if scheduler.running:
            scheduler.shutdown(wait=False)

    register(shutdown_scheduler)
    return scheduler


@logout_bp.post("/logout")
@token_required
def logout():
    try:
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