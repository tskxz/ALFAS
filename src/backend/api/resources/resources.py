from flask import Blueprint, current_app, g, jsonify, request
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import selectinload

from api.auth.authorization import role_required
from api.public import is_published_filter
from db import db
from models import (
    Healtharea,
    Quiz,
    QuizUser,
    Resource,
    Resourcelevel,
    ResourcelevelUser,
    ResourceUser,
    Resourcestate,
    Resourcetype,
)


resources_bp = Blueprint("resources", __name__)
RESOURCE_FIELDS = {
    "name",
    "description",
    "healtharea_id",
    "resourcetype_id",
    "resourcestate_id",
    "img_url",
    "badge_url",
}
REQUIRED_FIELDS = {
    "name",
    "healtharea_id",
    "resourcetype_id",
    "resourcestate_id",
}
REFERENCE_MODELS = {
    "healtharea_id": Healtharea,
    "resourcetype_id": Resourcetype,
    "resourcestate_id": Resourcestate,
}


def _serialize(resource):
    return {
        "id": resource.id,
        "name": resource.name,
        "description": resource.description,
        "healtharea_id": resource.healtharea_id,
        "resourcetype_id": resource.resourcetype_id,
        "resourcestate_id": resource.resourcestate_id,
        "healtharea": {
            "id": resource.healtharea.id,
            "title": resource.healtharea.title,
        },
        "resourcetype": {
            "id": resource.resourcetype.id,
            "type": resource.resourcetype.type,
        },
        "resourcestate": {
            "id": resource.resourcestate.id,
            "state": resource.resourcestate.state,
        },
        "img_url": resource.img_url,
        "badge_url": resource.badge_url,
    }


def _is_management_user():
    return bool(
        {"admin", "administrator", "manager"}
        & {role.strip().lower() for role in g.authenticated_roles}
    )


def _visible_resources_query():
    query = Resource.query.options(
        selectinload(Resource.healtharea),
        selectinload(Resource.resourcetype),
        selectinload(Resource.resourcestate),
    )
    if not _is_management_user():
        query = query.join(
            Resourcestate,
            Resource.resourcestate_id == Resourcestate.id,
        ).filter(is_published_filter())
    return query


def _validate_payload(data, partial=False):
    if not isinstance(data, dict) or not data:
        return None, "O pedido tem de conter um objeto JSON com campos."

    unexpected = set(data) - RESOURCE_FIELDS
    if unexpected:
        return None, "O pedido contém campos não suportados."
    missing = REQUIRED_FIELDS - set(data)
    if not partial and missing:
        return None, "Preencha os campos obrigatórios do recurso."

    updates = {}
    for field in ("name", "description", "img_url", "badge_url"):
        if field not in data:
            continue
        value = data[field]
        if field == "name":
            if not isinstance(value, str) or not 1 <= len(value.strip()) <= 255:
                return None, "O nome deve ter entre 1 e 255 caracteres."
            updates[field] = value.strip()
        elif field == "description":
            if value is not None and not isinstance(value, str):
                return None, "A descrição tem de ser texto."
            updates[field] = value.strip() if isinstance(value, str) else None
        else:
            if value is not None and not isinstance(value, str):
                return None, "Os URLs têm de ser texto."
            if isinstance(value, str):
                value = value.strip() or None
                if value is not None and len(value) > 500:
                    return None, "Os URLs não podem exceder 500 caracteres."
            updates[field] = value

    for field, model in REFERENCE_MODELS.items():
        if field not in data:
            continue
        value = data[field]
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            return None, f"Indique um {field} válido."
        if db.session.get(model, value) is None:
            return None, f"Indique um {field} existente."
        updates[field] = value

    return updates, None


def _has_history(resource_id):
    if ResourceUser.query.filter_by(resource_id=resource_id).first():
        return True
    if (
        ResourcelevelUser.query.join(
            Resourcelevel, ResourcelevelUser.resourcelevel_id == Resourcelevel.id
        )
        .filter(Resourcelevel.resource_id == resource_id)
        .first()
    ):
        return True
    return (
        QuizUser.query.join(Quiz, QuizUser.quiz_id == Quiz.id)
        .filter(Quiz.resource_id == resource_id)
        .first()
        is not None
    )


@resources_bp.get("/resources")
@role_required("Admin", "Administrator", "Manager", "Registado")
def list_resources():
    try:
        level = request.args.get("level")
        query = _visible_resources_query()
        if level is not None:
            try:
                level = int(level)
            except ValueError:
                return jsonify({"error": "O nível tem de ser um inteiro positivo."}), 400
            if level <= 0:
                return jsonify({"error": "O nível tem de ser um inteiro positivo."}), 400
            query = query.join(
                Resourcelevel,
                Resourcelevel.resource_id == Resource.id,
            ).filter(Resourcelevel.level == level)
        resources = query.order_by(Resource.id.asc()).all()
    except SQLAlchemyError:
        current_app.logger.exception("Erro ao consultar recursos.")
        return jsonify({"error": "Não foi possível carregar os recursos."}), 500
    items = [_serialize(resource) for resource in resources]
    if level is not None:
        for item in items:
            item["level"] = level
    return jsonify({"items": items}), 200


@resources_bp.post("/resources")
@role_required("Admin", "Administrator", "Manager")
def create_resource():
    try:
        updates, error = _validate_payload(request.get_json(silent=True))
        if error:
            return jsonify({"error": error}), 400
        resource = Resource(**updates)
        db.session.add(resource)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        current_app.logger.exception("Conflito de integridade ao criar um recurso.")
        return jsonify({"error": "Não foi possível criar o recurso devido a dados associados."}), 409
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Erro ao criar recurso.")
        return jsonify({"error": "Não foi possível criar o recurso."}), 500
    return jsonify({"resource": _serialize(resource)}), 201


@resources_bp.get("/resources/<int:resource_id>")
@role_required("Admin", "Administrator", "Manager", "Registado")
def get_resource(resource_id):
    try:
        resource = _visible_resources_query().filter_by(id=resource_id).first()
    except SQLAlchemyError:
        current_app.logger.exception("Erro ao consultar recurso %s.", resource_id)
        return jsonify({"error": "Não foi possível carregar o recurso."}), 500
    if resource is None:
        return jsonify({"error": "Recurso não encontrado."}), 404
    return jsonify({"resource": _serialize(resource)}), 200


@resources_bp.route("/resources/<int:resource_id>", methods=["PUT", "PATCH"])
@role_required("Admin", "Administrator", "Manager")
def update_resource(resource_id):
    try:
        updates, error = _validate_payload(
            request.get_json(silent=True),
            partial=True,
        )
        if error:
            return jsonify({"error": error}), 400
        resource = db.session.get(Resource, resource_id)
        if resource is None:
            return jsonify({"error": "Recurso não encontrado."}), 404
        for field, value in updates.items():
            setattr(resource, field, value)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        current_app.logger.exception("Conflito de integridade ao atualizar recurso %s.", resource_id)
        return jsonify({"error": "Não foi possível atualizar o recurso devido a dados associados."}), 409
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Erro ao atualizar recurso %s.", resource_id)
        return jsonify({"error": "Não foi possível atualizar o recurso."}), 500
    return jsonify({"resource": _serialize(resource)}), 200


@resources_bp.delete("/resources/<int:resource_id>")
@role_required("Admin", "Administrator", "Manager")
def delete_resource(resource_id):
    try:
        resource = db.session.get(Resource, resource_id)
        if resource is None:
            return jsonify({"error": "Recurso não encontrado."}), 404
        if _has_history(resource_id):
            return jsonify({
                "error": "O recurso tem inscrições, progresso ou resultados e não pode ser removido."
            }), 409
        db.session.delete(resource)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        current_app.logger.exception("Conflito de integridade ao remover recurso %s.", resource_id)
        return jsonify({"error": "O recurso tem dados associados e não pode ser removido."}), 409
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Erro ao remover recurso %s.", resource_id)
        return jsonify({"error": "Não foi possível remover o recurso."}), 500
    return "", 204
