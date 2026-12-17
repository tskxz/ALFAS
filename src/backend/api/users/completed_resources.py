from flask import current_app, g, jsonify
from sqlalchemy.exc import SQLAlchemyError

from api.auth.authorization import token_required
from api.users.profile import users_bp
from db import db
from models import Resource, ResourceUser, User

PRIVILEGED_ROLES = {"Administrator", "Admin", "Manager"}


@users_bp.get("/<int:user_id>/completed-resources")
@token_required
def get_completed_resources(user_id):
    # Privacidade: só o próprio ou Admin/Manager. Fica antes do 404 para não revelar que IDs existem.
    if g.authenticated_user_id != user_id and PRIVILEGED_ROLES.isdisjoint(g.authenticated_roles):
        return jsonify({"error": "Sem permissão para consultar este utilizador."}), 403

    try:
        if db.session.get(User, user_id) is None:
            return jsonify({"error": "Utilizador não encontrado."}), 404

        rows = (
            db.session.query(ResourceUser, Resource)
            .join(Resource, Resource.id == ResourceUser.resource_id)
            .filter(ResourceUser.user_id == user_id, ResourceUser.completed.is_(True))
            .order_by(ResourceUser.completed_at.desc())
            .all()
        )
    except SQLAlchemyError:
        current_app.logger.exception("Erro ao obter recursos concluídos do utilizador %s.", user_id)
        return jsonify({"error": "Erro ao obter os recursos concluídos."}), 500

    resources = [
        {
            "id": resource.id,
            "name": resource.name,
            "completed_at": ru.completed_at.isoformat() if ru.completed_at else None,
            "certificate_code": ru.certificate_code,
        }
        for ru, resource in rows
    ]
    return jsonify({"user_id": user_id, "total": len(resources), "resources": resources}), 200