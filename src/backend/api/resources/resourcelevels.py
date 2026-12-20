from flask import Blueprint, current_app, g, jsonify, request
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import selectinload

from api.auth.authorization import role_required
from api.public import is_published_filter
from db import db
from models import Resource, Resourcelevel, ResourcelevelUser, Resourcestate


resourcelevels_bp = Blueprint("resourcelevels", __name__)
LEVEL_FIELDS = {
    "level",
    "title",
    "description",
    "video_url",
    "pdf_url",
    "resourcestate_id",
}
REQUIRED_FIELDS = {"level", "title", "resourcestate_id"}


def _serialize(resourcelevel):
    return {
        "id": resourcelevel.id,
        "resource_id": resourcelevel.resource_id,
        "level": resourcelevel.level,
        "title": resourcelevel.title,
        "description": resourcelevel.description,
        "video_url": resourcelevel.video_url,
        "pdf_url": resourcelevel.pdf_url,
        "resourcestate_id": resourcelevel.resourcestate_id,
        "resource": {
            "id": resourcelevel.resource.id,
            "name": resourcelevel.resource.name,
        },
        "resourcestate": {
            "id": resourcelevel.resourcestate.id,
            "state": resourcelevel.resourcestate.state,
        },
    }


def _is_management_user():
    return bool(
        {"admin", "administrator", "manager"}
        & {role.strip().lower() for role in g.authenticated_roles}
    )


def _visible_resource_query(resource_id):
    query = Resource.query.filter_by(id=resource_id)
    if not _is_management_user():
        query = query.join(
            Resourcestate,
            Resource.resourcestate_id == Resourcestate.id,
        ).filter(is_published_filter())
    return query


def _visible_levels_query(resource_id):
    query = Resourcelevel.query.options(
        selectinload(Resourcelevel.resource),
        selectinload(Resourcelevel.resourcestate),
    ).filter_by(resource_id=resource_id)
    if not _is_management_user():
        query = query.join(
            Resourcestate,
            Resourcelevel.resourcestate_id == Resourcestate.id,
        ).filter(is_published_filter())
    return query


def _validate_payload(data, partial=False):
    if not isinstance(data, dict) or not data:
        return None, "O pedido tem de conter um objeto JSON com campos."
    if set(data) - LEVEL_FIELDS:
        return None, "O pedido contém campos não suportados."
    if not partial and REQUIRED_FIELDS - set(data):
        return None, "Preencha os campos obrigatórios do nível."

    updates = {}
    if "level" in data:
        value = data["level"]
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            return None, "O número do nível tem de ser um inteiro positivo."
        updates["level"] = value
    if "title" in data:
        value = data["title"]
        if not isinstance(value, str) or not 1 <= len(value.strip()) <= 255:
            return None, "O título deve ter entre 1 e 255 caracteres."
        updates["title"] = value.strip()
    if "description" in data:
        value = data["description"]
        if value is not None and not isinstance(value, str):
            return None, "A descrição tem de ser texto."
        updates["description"] = value.strip() if isinstance(value, str) else None
    for field in ("video_url", "pdf_url"):
        if field not in data:
            continue
        value = data[field]
        if value is not None and not isinstance(value, str):
            return None, "Os URLs têm de ser texto."
        if isinstance(value, str):
            value = value.strip() or None
            if value is not None and len(value) > 500:
                return None, "Os URLs não podem exceder 500 caracteres."
        updates[field] = value
    if "resourcestate_id" in data:
        state_id = data["resourcestate_id"]
        if isinstance(state_id, bool) or not isinstance(state_id, int) or state_id <= 0:
            return None, "Indique um estado válido."
        if db.session.get(Resourcestate, state_id) is None:
            return None, "Indique um estado existente."
        updates["resourcestate_id"] = state_id
    return updates, None


def _level_conflict(resource_id, level, exclude_id=None):
    query = Resourcelevel.query.filter_by(resource_id=resource_id, level=level)
    if exclude_id is not None:
        query = query.filter(Resourcelevel.id != exclude_id)
    return query.first() is not None


@resourcelevels_bp.get("/resources/<int:resource_id>/levels")
@role_required("Admin", "Administrator", "Manager", "Registado")
def list_resource_levels(resource_id):
    try:
        if _visible_resource_query(resource_id).first() is None:
            return jsonify({"error": "Recurso não encontrado."}), 404
        levels = _visible_levels_query(resource_id).order_by(
            Resourcelevel.level.asc(),
            Resourcelevel.id.asc(),
        ).all()
    except SQLAlchemyError:
        current_app.logger.exception("Erro ao consultar níveis do recurso %s.", resource_id)
        return jsonify({"error": "Não foi possível carregar os níveis do recurso."}), 500
    return jsonify({"items": [_serialize(level) for level in levels]}), 200


@resourcelevels_bp.post("/resources/<int:resource_id>/levels")
@role_required("Admin", "Administrator", "Manager")
def create_resource_level(resource_id):
    try:
        updates, error = _validate_payload(request.get_json(silent=True))
        if error:
            return jsonify({"error": error}), 400
        if db.session.get(Resource, resource_id) is None:
            return jsonify({"error": "Recurso não encontrado."}), 404
        if _level_conflict(resource_id, updates["level"]):
            return jsonify({"error": "Já existe um nível com este número neste recurso."}), 409
        resourcelevel = Resourcelevel(resource_id=resource_id, **updates)
        db.session.add(resourcelevel)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        current_app.logger.exception("Conflito de integridade ao criar nível.")
        return jsonify({"error": "Não foi possível criar o nível devido a dados associados."}), 409
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Erro ao criar nível do recurso %s.", resource_id)
        return jsonify({"error": "Não foi possível criar o nível."}), 500
    return jsonify({"resourcelevel": _serialize(resourcelevel)}), 201


@resourcelevels_bp.get(
    "/resources/<int:resource_id>/levels/<int:resourcelevel_id>"
)
@role_required("Admin", "Administrator", "Manager", "Registado")
def get_resource_level(resource_id, resourcelevel_id):
    try:
        if _visible_resource_query(resource_id).first() is None:
            return jsonify({"error": "Nível não encontrado neste recurso."}), 404
        resourcelevel = _visible_levels_query(resource_id).filter_by(
            id=resourcelevel_id,
        ).first()
    except SQLAlchemyError:
        current_app.logger.exception("Erro ao consultar nível %s.", resourcelevel_id)
        return jsonify({"error": "Não foi possível carregar o nível."}), 500
    if resourcelevel is None:
        return jsonify({"error": "Nível não encontrado neste recurso."}), 404
    return jsonify({"resourcelevel": _serialize(resourcelevel)}), 200


@resourcelevels_bp.route(
    "/resources/<int:resource_id>/levels/<int:resourcelevel_id>",
    methods=["PUT", "PATCH"],
)
@role_required("Admin", "Administrator", "Manager")
def update_resource_level(resource_id, resourcelevel_id):
    try:
        updates, error = _validate_payload(
            request.get_json(silent=True),
            partial=True,
        )
        if error:
            return jsonify({"error": error}), 400
        resourcelevel = Resourcelevel.query.filter_by(
            id=resourcelevel_id,
            resource_id=resource_id,
        ).first()
        if resourcelevel is None:
            return jsonify({"error": "Nível não encontrado neste recurso."}), 404
        if "level" in updates and _level_conflict(
            resource_id,
            updates["level"],
            exclude_id=resourcelevel_id,
        ):
            return jsonify({"error": "Já existe um nível com este número neste recurso."}), 409
        for field, value in updates.items():
            setattr(resourcelevel, field, value)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        current_app.logger.exception("Conflito de integridade ao atualizar nível %s.", resourcelevel_id)
        return jsonify({"error": "Não foi possível atualizar o nível devido a dados associados."}), 409
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Erro ao atualizar nível %s.", resourcelevel_id)
        return jsonify({"error": "Não foi possível atualizar o nível."}), 500
    return jsonify({"resourcelevel": _serialize(resourcelevel)}), 200


@resourcelevels_bp.delete(
    "/resources/<int:resource_id>/levels/<int:resourcelevel_id>"
)
@role_required("Admin", "Administrator", "Manager")
def delete_resource_level(resource_id, resourcelevel_id):
    try:
        resourcelevel = Resourcelevel.query.filter_by(
            id=resourcelevel_id,
            resource_id=resource_id,
        ).first()
        if resourcelevel is None:
            return jsonify({"error": "Nível não encontrado neste recurso."}), 404
        if ResourcelevelUser.query.filter_by(resourcelevel_id=resourcelevel_id).first():
            return jsonify({
                "error": "O nível tem progresso associado e não pode ser removido."
            }), 409
        db.session.delete(resourcelevel)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        current_app.logger.exception("Conflito de integridade ao remover nível %s.", resourcelevel_id)
        return jsonify({"error": "O nível tem dados associados e não pode ser removido."}), 409
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Erro ao remover nível %s.", resourcelevel_id)
        return jsonify({"error": "Não foi possível remover o nível."}), 500
    return "", 204
