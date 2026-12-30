from flask import Blueprint, current_app, jsonify, request
from sqlalchemy.exc import SQLAlchemyError

from api.auth.authorization import role_required
from db import db
from models import Answer, Qastate, Question, QuizUser


answers_bp = Blueprint("answers", __name__)
MANAGEMENT_ROLES = ("Manager", "Admin", "Administrator")
EDITABLE_FIELDS = {"answer", "correct", "qastate_id"}


def _serialize_answer(answer):
    return {
        "id": answer.id,
        "answer": answer.answer,
        "question_id": answer.question_id,
        "correct": answer.correct,
        "qastate_id": answer.qastate_id,
    }


def _json_object():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None, (jsonify({"error": "O corpo do pedido tem de ser um objeto JSON."}), 400)
    return data, None


def _get_question(question_id):
    question = db.session.get(Question, question_id)
    if question is None:
        return None, (jsonify({"error": "Pergunta não encontrada."}), 404)
    return question, None


def _quiz_has_results(quiz_id):
    return (
        db.session.query(QuizUser.id)
        .filter(QuizUser.quiz_id == quiz_id)
        .first()
        is not None
    )


def _question_is_locked(question):
    return _quiz_has_results(question.quiz_id)


def _validate_answer_text(value):
    if not isinstance(value, str) or not value.strip():
        return None, "O texto da resposta é obrigatório."
    return value.strip(), None


def _validate_correct(value):
    if not isinstance(value, bool):
        return None, "O campo correct tem de ser booleano."
    return value, None


def _validate_qastate(qastate_id):
    if isinstance(qastate_id, bool) or not isinstance(qastate_id, int) or qastate_id <= 0:
        return None, "Indique um estado válido."
    qastate = db.session.get(Qastate, qastate_id)
    if qastate is None:
        return None, "Estado não encontrado."
    return qastate, None


@answers_bp.post("/questions/<int:question_id>/answers")
@role_required(MANAGEMENT_ROLES)
def create_answer(question_id):
    data, error_response = _json_object()
    if error_response:
        return error_response
    unexpected_fields = set(data) - EDITABLE_FIELDS
    if unexpected_fields:
        return jsonify({"error": "O pedido contém campos não permitidos."}), 400
    if "answer" not in data or "correct" not in data or "qastate_id" not in data:
        return jsonify({"error": "Indique answer, correct e qastate_id."}), 400

    answer_text, error = _validate_answer_text(data["answer"])
    if error:
        return jsonify({"error": error}), 400
    correct, error = _validate_correct(data["correct"])
    if error:
        return jsonify({"error": error}), 400

    try:
        question, error_response = _get_question(question_id)
        if error_response:
            return error_response
        qastate, error = _validate_qastate(data["qastate_id"])
        if error:
            return jsonify({"error": error}), 400
        if _question_is_locked(question):
            return jsonify({"error": "O questionário já tem resultados; as opções estão bloqueadas."}), 409

        answer = Answer(
            answer=answer_text,
            question_id=question.id,
            correct=correct,
            qastate_id=qastate.id,
        )
        db.session.add(answer)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Erro ao criar resposta para a pergunta %s.", question_id)
        return jsonify({"error": "Não foi possível criar a resposta."}), 500

    return jsonify({"answer": _serialize_answer(answer)}), 201


@answers_bp.get("/questions/<int:question_id>/answers")
@role_required(MANAGEMENT_ROLES)
def list_answers(question_id):
    try:
        _, error_response = _get_question(question_id)
        if error_response:
            return error_response
        answers = (
            Answer.query.filter_by(question_id=question_id)
            .order_by(Answer.id.asc())
            .all()
        )
    except SQLAlchemyError:
        current_app.logger.exception("Erro ao listar respostas da pergunta %s.", question_id)
        return jsonify({"error": "Não foi possível listar as respostas."}), 500
    return jsonify({"items": [_serialize_answer(answer) for answer in answers]}), 200


@answers_bp.get("/answers/<int:answer_id>")
@role_required(MANAGEMENT_ROLES)
def get_answer(answer_id):
    try:
        answer = db.session.get(Answer, answer_id)
    except SQLAlchemyError:
        current_app.logger.exception("Erro ao consultar a resposta %s.", answer_id)
        return jsonify({"error": "Não foi possível consultar a resposta."}), 500
    if answer is None:
        return jsonify({"error": "Resposta não encontrada."}), 404
    return jsonify({"answer": _serialize_answer(answer)}), 200


@answers_bp.patch("/answers/<int:answer_id>")
@role_required(MANAGEMENT_ROLES)
def update_answer(answer_id):
    data, error_response = _json_object()
    if error_response:
        return error_response
    if not data:
        return jsonify({"error": "Indique os campos da resposta a atualizar."}), 400
    unexpected_fields = set(data) - EDITABLE_FIELDS
    if unexpected_fields:
        return jsonify({"error": "O pedido contém campos não permitidos."}), 400

    updates = {}
    if "answer" in data:
        answer_text, error = _validate_answer_text(data["answer"])
        if error:
            return jsonify({"error": error}), 400
        updates["answer"] = answer_text
    if "correct" in data:
        correct, error = _validate_correct(data["correct"])
        if error:
            return jsonify({"error": error}), 400
        updates["correct"] = correct
    if "qastate_id" in data:
        try:
            qastate, error = _validate_qastate(data["qastate_id"])
        except SQLAlchemyError:
            db.session.rollback()
            current_app.logger.exception("Erro ao validar o estado da resposta %s.", answer_id)
            return jsonify({"error": "Não foi possível validar o estado da resposta."}), 500
        if error:
            return jsonify({"error": error}), 400
        updates["qastate_id"] = qastate.id

    try:
        answer = db.session.get(Answer, answer_id)
        if answer is None:
            return jsonify({"error": "Resposta não encontrada."}), 404
        question = db.session.get(Question, answer.question_id)
        if question is None:
            return jsonify({"error": "Pergunta não encontrada."}), 404
        if _question_is_locked(question):
            return jsonify({"error": "O questionário já tem resultados; as opções estão bloqueadas."}), 409

        for field, value in updates.items():
            setattr(answer, field, value)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Erro ao atualizar a resposta %s.", answer_id)
        return jsonify({"error": "Não foi possível atualizar a resposta."}), 500
    return jsonify({"answer": _serialize_answer(answer)}), 200


@answers_bp.delete("/answers/<int:answer_id>")
@role_required(MANAGEMENT_ROLES)
def delete_answer(answer_id):
    try:
        answer = db.session.get(Answer, answer_id)
        if answer is None:
            return jsonify({"error": "Resposta não encontrada."}), 404
        question = db.session.get(Question, answer.question_id)
        if question is None:
            return jsonify({"error": "Pergunta não encontrada."}), 404
        if _question_is_locked(question):
            return jsonify({"error": "O questionário já tem resultados; as opções estão bloqueadas."}), 409
        db.session.delete(answer)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Erro ao remover a resposta %s.", answer_id)
        return jsonify({"error": "Não foi possível remover a resposta."}), 500
    return "", 204
