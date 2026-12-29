from flask import Blueprint, current_app, g, jsonify, request
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import selectinload

from api.auth.authorization import role_required
from db import db
from models import (
    Answer,
    Qastate,
    Question,
    Quiz,
    QuizUser,
    Quiztype,
    Resource,
    Resourcestate,
)


quizzes_bp = Blueprint("quizzes", __name__)
QUIZ_FIELDS = {"name", "description", "resource_id", "quiztype_id", "qastate_id"}
REQUIRED_FIELDS = {"name", "resource_id", "quiztype_id", "qastate_id"}
MANAGEMENT_ROLES = {"admin", "administrator", "manager"}


def _is_management_user():
    return bool(
        MANAGEMENT_ROLES
        & {role.strip().lower() for role in g.authenticated_roles}
    )


def _visible_quizzes_query():
    query = Quiz.query.options(
        selectinload(Quiz.resource),
        selectinload(Quiz.quiztype),
        selectinload(Quiz.qastate),
    )
    if not _is_management_user():
        query = (
            query.join(Qastate, Quiz.qastate_id == Qastate.id)
            .join(Resource, Quiz.resource_id == Resource.id)
            .join(Resourcestate, Resource.resourcestate_id == Resourcestate.id)
            .filter(db.func.lower(db.func.trim(Qastate.state)) == "publicado")
            .filter(db.func.lower(db.func.trim(Resourcestate.state)) == "publicado")
        )
    return query


def _serialize(quiz):
    return {
        "id": quiz.id,
        "name": quiz.name,
        "description": quiz.description,
        "resource_id": quiz.resource_id,
        "quiztype_id": quiz.quiztype_id,
        "qastate_id": quiz.qastate_id,
        "resource": {
            "id": quiz.resource.id,
            "name": quiz.resource.name,
        },
        "quiztype": {
            "id": quiz.quiztype.id,
            "type": quiz.quiztype.type,
        },
        "qastate": {
            "id": quiz.qastate.id,
            "state": quiz.qastate.state,
        },
    }


def _validate_payload(data, partial=False):
    if not isinstance(data, dict) or not data:
        return None, "O pedido tem de conter um objeto JSON com campos."
    if set(data) - QUIZ_FIELDS:
        return None, "O pedido contém campos não suportados."
    if not partial and REQUIRED_FIELDS - set(data):
        return None, "Preencha os campos obrigatórios do questionário."

    updates = {}
    if "name" in data:
        name = data["name"]
        if not isinstance(name, str) or not 1 <= len(name.strip()) <= 255:
            return None, "O nome deve ter entre 1 e 255 caracteres."
        updates["name"] = name.strip()
    if "description" in data:
        description = data["description"]
        if description is not None and not isinstance(description, str):
            return None, "A descrição tem de ser texto."
        updates["description"] = (
            description.strip() if isinstance(description, str) else None
        )

    for field, model in (
        ("resource_id", Resource),
        ("quiztype_id", Quiztype),
        ("qastate_id", Qastate),
    ):
        if field not in data:
            continue
        value = data[field]
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            return None, f"Indique um {field} válido."
        if db.session.get(model, value) is None:
            return None, f"Indique um {field} existente."
        updates[field] = value
    return updates, None


def _parse_resource_filter():
    resource_id = request.args.get("resource_id")
    if resource_id is None:
        return None, None
    try:
        resource_id = int(resource_id)
    except ValueError:
        return None, (jsonify({"error": "O resource_id tem de ser um inteiro positivo."}), 400)
    if resource_id <= 0:
        return None, (jsonify({"error": "O resource_id tem de ser um inteiro positivo."}), 400)
    return resource_id, None


@quizzes_bp.get("/quizzes")
@role_required("Admin", "Administrator", "Manager", "Registado")
def list_quizzes():
    resource_id, error_response = _parse_resource_filter()
    if error_response:
        return error_response
    try:
        query = _visible_quizzes_query()
        if resource_id is not None:
            query = query.filter(Quiz.resource_id == resource_id)
        quizzes = query.order_by(Quiz.id.asc()).all()
    except SQLAlchemyError:
        current_app.logger.exception("Erro ao consultar questionários.")
        return jsonify({"error": "Não foi possível carregar os questionários."}), 500
    return jsonify({"items": [_serialize(quiz) for quiz in quizzes]}), 200


@quizzes_bp.post("/quizzes")
@role_required("Admin", "Administrator", "Manager")
def create_quiz():
    try:
        values, error = _validate_payload(request.get_json(silent=True))
        if error:
            return jsonify({"error": error}), 400
        quiz = Quiz(**values)
        db.session.add(quiz)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        current_app.logger.exception("Conflito de integridade ao criar questionário.")
        return jsonify({"error": "Não foi possível criar o questionário devido a dados associados."}), 409
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Erro ao criar questionário.")
        return jsonify({"error": "Não foi possível criar o questionário."}), 500
    return jsonify({"quiz": _serialize(quiz)}), 201


@quizzes_bp.get("/quizzes/<int:quiz_id>")
@role_required("Admin", "Administrator", "Manager", "Registado")
def get_quiz(quiz_id):
    try:
        quiz = _visible_quizzes_query().filter_by(id=quiz_id).first()
    except SQLAlchemyError:
        current_app.logger.exception("Erro ao consultar questionário %s.", quiz_id)
        return jsonify({"error": "Não foi possível carregar o questionário."}), 500
    if quiz is None:
        return jsonify({"error": "Questionário não encontrado."}), 404
    return jsonify({"quiz": _serialize(quiz)}), 200


@quizzes_bp.route("/quizzes/<int:quiz_id>", methods=["PUT", "PATCH"])
@role_required("Admin", "Administrator", "Manager")
def update_quiz(quiz_id):
    partial = request.method == "PATCH"
    try:
        values, error = _validate_payload(request.get_json(silent=True), partial=partial)
        if error:
            return jsonify({"error": error}), 400
        if request.method == "PUT" and "description" not in values:
            values["description"] = None
        quiz = db.session.get(Quiz, quiz_id)
        if quiz is None:
            return jsonify({"error": "Questionário não encontrado."}), 404
        for field, value in values.items():
            setattr(quiz, field, value)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        current_app.logger.exception("Conflito de integridade ao atualizar questionário %s.", quiz_id)
        return jsonify({"error": "Não foi possível atualizar o questionário devido a dados associados."}), 409
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Erro ao atualizar questionário %s.", quiz_id)
        return jsonify({"error": "Não foi possível atualizar o questionário."}), 500
    return jsonify({"quiz": _serialize(quiz)}), 200


@quizzes_bp.delete("/quizzes/<int:quiz_id>")
@role_required("Admin", "Administrator", "Manager")
def delete_quiz(quiz_id):
    try:
        quiz = db.session.get(Quiz, quiz_id)
        if quiz is None:
            return jsonify({"error": "Questionário não encontrado."}), 404

        question_ids = db.select(Question.id).filter_by(quiz_id=quiz_id)
        Answer.query.filter(Answer.question_id.in_(question_ids)).delete(
            synchronize_session=False
        )
        Question.query.filter_by(quiz_id=quiz_id).delete(synchronize_session=False)
        QuizUser.query.filter_by(quiz_id=quiz_id).delete(synchronize_session=False)
        db.session.delete(quiz)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        current_app.logger.exception("Conflito de integridade ao remover questionário %s.", quiz_id)
        return jsonify({"error": "O questionário tem dados associados e não pode ser removido."}), 409
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Erro ao remover questionário %s.", quiz_id)
        return jsonify({"error": "Não foi possível remover o questionário."}), 500
    return "", 204
