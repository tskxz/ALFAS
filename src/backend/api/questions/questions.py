from flask import Blueprint, current_app, g, jsonify, request
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import aliased, selectinload

from api.auth.authorization import role_required
from db import db
from models import Answer, Qastate, Question, Quiz, Resource, Resourcestate


questions_bp = Blueprint("questions", __name__)
QUESTION_FIELDS = {"title", "quiz_id", "qastate_id"}
REQUIRED_FIELDS = {"title", "quiz_id", "qastate_id"}
MANAGEMENT_ROLES = {"admin", "administrator", "manager"}


def _is_management_user():
    return bool(
        MANAGEMENT_ROLES
        & {role.strip().lower() for role in g.authenticated_roles}
    )


def _visible_questions_query(quiz_id):
    query = Question.query.options(
        selectinload(Question.quiz),
        selectinload(Question.qastate),
    ).filter_by(quiz_id=quiz_id)
    if not _is_management_user():
        question_state = aliased(Qastate)
        quiz_state = aliased(Qastate)
        query = (
            query.join(question_state, Question.qastate_id == question_state.id)
            .join(Quiz, Question.quiz_id == Quiz.id)
            .join(quiz_state, Quiz.qastate_id == quiz_state.id)
            .join(Resource, Quiz.resource_id == Resource.id)
            .join(Resourcestate, Resource.resourcestate_id == Resourcestate.id)
            .filter(db.func.lower(db.func.trim(question_state.state)) == "publicado")
            .filter(db.func.lower(db.func.trim(quiz_state.state)) == "publicado")
            .filter(db.func.lower(db.func.trim(Resourcestate.state)) == "publicado")
        )
    return query


def _serialize(question):
    return {
        "id": question.id,
        "title": question.title,
        "quiz_id": question.quiz_id,
        "qastate_id": question.qastate_id,
        "quiz": {
            "id": question.quiz.id,
            "name": question.quiz.name,
        },
        "qastate": {
            "id": question.qastate.id,
            "state": question.qastate.state,
        },
    }


def _validate_payload(data, partial=False):
    if not isinstance(data, dict) or not data:
        return None, "O pedido tem de conter um objeto JSON com campos."
    if set(data) - QUESTION_FIELDS:
        return None, "O pedido contém campos não suportados."
    if not partial and REQUIRED_FIELDS - set(data):
        return None, "Preencha os campos obrigatórios da pergunta."

    updates = {}
    if "title" in data:
        title = data["title"]
        if not isinstance(title, str) or not title.strip():
            return None, "O texto da pergunta é obrigatório."
        updates["title"] = title.strip()
    if "quiz_id" in data:
        quiz_id = data["quiz_id"]
        if isinstance(quiz_id, bool) or not isinstance(quiz_id, int) or quiz_id <= 0:
            return None, "Indique um quiz_id válido."
        if db.session.get(Quiz, quiz_id) is None:
            return None, "Indique um questionário existente."
        updates["quiz_id"] = quiz_id
    if "qastate_id" in data:
        state_id = data["qastate_id"]
        if isinstance(state_id, bool) or not isinstance(state_id, int) or state_id <= 0:
            return None, "Indique um estado válido."
        if db.session.get(Qastate, state_id) is None:
            return None, "Indique um estado existente."
        updates["qastate_id"] = state_id
    return updates, None


def _quiz_exists(quiz_id):
    return db.session.get(Quiz, quiz_id) is not None


@questions_bp.get("/quizzes/<int:quiz_id>/questions")
@role_required("Admin", "Administrator", "Manager", "Registado")
def list_questions(quiz_id):
    try:
        if not _quiz_exists(quiz_id):
            return jsonify({"error": "Questionário não encontrado."}), 404
        questions = _visible_questions_query(quiz_id).order_by(Question.id.asc()).all()
    except SQLAlchemyError:
        current_app.logger.exception("Erro ao consultar perguntas do questionário %s.", quiz_id)
        return jsonify({"error": "Não foi possível carregar as perguntas."}), 500
    return jsonify({"items": [_serialize(question) for question in questions]}), 200


@questions_bp.post("/quizzes/<int:quiz_id>/questions")
@role_required("Admin", "Administrator", "Manager")
def create_question(quiz_id):
    try:
        values, error = _validate_payload(request.get_json(silent=True))
        if error:
            return jsonify({"error": error}), 400
        if not _quiz_exists(quiz_id):
            return jsonify({"error": "Questionário não encontrado."}), 404
        if values["quiz_id"] != quiz_id:
            return jsonify({"error": "A pergunta deve pertencer ao questionário indicado na rota."}), 400
        question = Question(**values)
        db.session.add(question)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        current_app.logger.exception("Conflito de integridade ao criar pergunta.")
        return jsonify({"error": "Não foi possível criar a pergunta devido a dados associados."}), 409
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Erro ao criar pergunta.")
        return jsonify({"error": "Não foi possível criar a pergunta."}), 500
    return jsonify({"question": _serialize(question)}), 201


@questions_bp.get("/quizzes/<int:quiz_id>/questions/<int:question_id>")
@role_required("Admin", "Administrator", "Manager", "Registado")
def get_question(quiz_id, question_id):
    try:
        question = _visible_questions_query(quiz_id).filter_by(id=question_id).first()
    except SQLAlchemyError:
        current_app.logger.exception("Erro ao consultar pergunta %s.", question_id)
        return jsonify({"error": "Não foi possível carregar a pergunta."}), 500
    if question is None:
        return jsonify({"error": "Pergunta não encontrada neste questionário."}), 404
    return jsonify({"question": _serialize(question)}), 200


@questions_bp.route(
    "/quizzes/<int:quiz_id>/questions/<int:question_id>",
    methods=["PUT", "PATCH"],
)
@role_required("Admin", "Administrator", "Manager")
def update_question(quiz_id, question_id):
    partial = request.method == "PATCH"
    try:
        values, error = _validate_payload(
            request.get_json(silent=True),
            partial=partial,
        )
        if error:
            return jsonify({"error": error}), 400
        if "quiz_id" in values and values["quiz_id"] != quiz_id:
            return jsonify({"error": "Não é permitido mover a pergunta para outro questionário."}), 400
        question = Question.query.filter_by(id=question_id, quiz_id=quiz_id).first()
        if question is None:
            return jsonify({"error": "Pergunta não encontrada neste questionário."}), 404
        if Answer.query.filter_by(question_id=question_id).first():
            return jsonify({
                "error": "A pergunta tem respostas associadas e não pode ser editada."
            }), 409
        for field, value in values.items():
            setattr(question, field, value)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        current_app.logger.exception("Conflito de integridade ao atualizar pergunta %s.", question_id)
        return jsonify({"error": "Não foi possível atualizar a pergunta devido a dados associados."}), 409
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Erro ao atualizar pergunta %s.", question_id)
        return jsonify({"error": "Não foi possível atualizar a pergunta."}), 500
    return jsonify({"question": _serialize(question)}), 200


@questions_bp.delete("/quizzes/<int:quiz_id>/questions/<int:question_id>")
@role_required("Admin", "Administrator", "Manager")
def delete_question(quiz_id, question_id):
    try:
        question = Question.query.filter_by(id=question_id, quiz_id=quiz_id).first()
        if question is None:
            return jsonify({"error": "Pergunta não encontrada neste questionário."}), 404
        if Answer.query.filter_by(question_id=question_id).first():
            return jsonify({
                "error": "A pergunta tem respostas associadas e não pode ser removida."
            }), 409
        db.session.delete(question)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        current_app.logger.exception("Conflito de integridade ao remover pergunta %s.", question_id)
        return jsonify({"error": "A pergunta tem dados associados e não pode ser removida."}), 409
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Erro ao remover pergunta %s.", question_id)
        return jsonify({"error": "Não foi possível remover a pergunta."}), 500
    return "", 204
