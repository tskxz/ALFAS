from flask import Blueprint, current_app, g, jsonify
from sqlalchemy.exc import SQLAlchemyError

from api.auth.authorization import token_required
from db import db
from models import User, Userstate


metrics_bp = Blueprint("metrics", __name__)
METRICS_ROLES = {"Admin", "Manager"}


@metrics_bp.get("/users-count")
@token_required
def get_users_count():
    if METRICS_ROLES.isdisjoint(g.authenticated_roles):
        return jsonify({"error": "Não tem permissões para consultar estas métricas."}), 403

    active_user = db.func.lower(db.func.trim(Userstate.state)) == "ativo"
    try:
        total_users, active_users = (
            db.session.query(
                db.func.count(User.id),
                db.func.count(db.case((active_user, User.id))),
            )
            .outerjoin(Userstate, User.userstate_id == Userstate.id)
            .one()
        )
    except SQLAlchemyError:
        current_app.logger.exception("Erro ao consultar a contagem de utilizadores.")
        return (
            jsonify({"error": "Não foi possível consultar as métricas de utilizadores."}),
            500,
        )

    return jsonify({"total_users": total_users, "active_users": active_users}), 200
