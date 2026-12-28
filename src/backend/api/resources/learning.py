from datetime import datetime
from decimal import Decimal

from flask import Blueprint, current_app, g, jsonify, request
from sqlalchemy.exc import SQLAlchemyError

from api.auth.authorization import token_required
from db import db
from models import (
    Answer,
    Qastate,
    Question,
    Quiz,
    QuizUser,
    QuizUserAnswer,
    Quiztype,
    Resource,
    Resourcelevel,
    ResourcelevelUser,
    Resourcestate,
    ResourceUser,
)

learning_bp = Blueprint("resource_learning", __name__)

QUIZ_TYPES = {"diagnostic": "Diagnóstico", "final": "Final"}
PUBLISHED = db.func.lower(db.func.trim(Qastate.state)) == "publicado"


def _published_resource(resource_id):
    return (
        db.session.query(Resource)
        .join(Resourcestate, Resource.resourcestate_id == Resourcestate.id)
        .filter(
            Resource.id == resource_id,
            db.func.lower(db.func.trim(Resourcestate.state)) == "publicado",
        )
        .first()
    )


def _published_quiz(resource_id, quiz_type):
    return (
        db.session.query(Quiz)
        .join(Quiztype, Quiz.quiztype_id == Quiztype.id)
        .join(Qastate, Quiz.qastate_id == Qastate.id)
        .filter(
            Quiz.resource_id == resource_id,
            db.func.lower(db.func.trim(Quiztype.type)) == quiz_type.lower(),
            PUBLISHED,
        )
        .first()
    )


def _published_levels(resource_id):
    return (
        db.session.query(Resourcelevel)
        .join(Resourcestate, Resourcelevel.resourcestate_id == Resourcestate.id)
        .filter(
            Resourcelevel.resource_id == resource_id,
            db.func.lower(db.func.trim(Resourcestate.state)) == "publicado",
        )
        .order_by(Resourcelevel.level.asc(), Resourcelevel.id.asc())
        .all()
    )


def _has_quiz_result(user_id, quiz_id):
    return (
        db.session.query(QuizUser.id)
        .filter_by(user_id=user_id, quiz_id=quiz_id)
        .first()
        is not None
    )


def _learning_context(resource, user_id):
    quizzes = {
        kind: _published_quiz(resource.id, name)
        for kind, name in QUIZ_TYPES.items()
    }
    if any(quiz is None for quiz in quizzes.values()):
        return None

    levels = _published_levels(resource.id)
    progress = {}
    if levels:
        progress = {
            row.resourcelevel_id: row.progress
            for row in ResourcelevelUser.query.filter(
                ResourcelevelUser.user_id == user_id,
                ResourcelevelUser.resourcelevel_id.in_([level.id for level in levels]),
            ).all()
        }

    resource_user = ResourceUser.query.filter_by(
        user_id=user_id,
        resource_id=resource.id,
    ).first()
    diagnostic_completed = _has_quiz_result(user_id, quizzes["diagnostic"].id)
    content_completed = bool(resource_user and resource_user.completed) or (
        bool(levels)
        and all(
            progress.get(level.id, Decimal("0")) >= Decimal("100")
            for level in levels
        )
    )
    final_completed = _has_quiz_result(user_id, quizzes["final"].id)

    return {
        "quizzes": quizzes,
        "levels": levels,
        "progress": progress,
        "resource_user": resource_user,
        "diagnostic_completed": diagnostic_completed,
        "content_completed": content_completed,
        "final_completed": final_completed,
    }


def _status(context):
    return {
        "diagnostic": "completed" if context["diagnostic_completed"] else "available",
        "content": (
            "blocked"
            if not context["diagnostic_completed"]
            else "completed"
            if context["content_completed"]
            else "available"
        ),
        "final": (
            "completed"
            if context["final_completed"]
            else "available"
            if context["diagnostic_completed"] and context["content_completed"]
            else "blocked"
        ),
    }


@learning_bp.get("/resources/<int:resource_id>/learning")
@token_required
def get_learning_progress(resource_id):
    try:
        resource = _published_resource(resource_id)
        if resource is None:
            return jsonify({"error": "Recurso não encontrado."}), 404

        context = _learning_context(resource, g.authenticated_user_id)
        if context is None:
            return jsonify({"error": "Os questionários deste recurso ainda não estão disponíveis."}), 409

        statuses = _status(context)
        levels = []
        if context["diagnostic_completed"]:
            previous_levels_completed = True
            for level in context["levels"]:
                completed = context["content_completed"] or (
                    context["progress"].get(level.id, Decimal("0")) >= Decimal("100")
                )
                level_status = (
                    "completed"
                    if completed
                    else "available"
                    if previous_levels_completed
                    else "blocked"
                )
                levels.append(
                    {
                        "id": level.id,
                        "level": level.level,
                        "title": level.title,
                        "description": (
                            level.description if level_status != "blocked" else None
                        ),
                        "video_url": level.video_url if level_status != "blocked" else None,
                        "pdf_url": level.pdf_url if level_status != "blocked" else None,
                        "status": level_status,
                    }
                )
                previous_levels_completed = previous_levels_completed and completed
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception(
            "Erro ao carregar o progresso do recurso %s.", resource_id
        )
        return jsonify({"error": "Não foi possível carregar o progresso do recurso."}), 500

    return jsonify(
        {
            "resource": {"id": resource.id, "name": resource.name},
            "status": statuses,
            "levels": levels,
        }
    ), 200


@learning_bp.get("/resources/<int:resource_id>/quizzes/<quiz_kind>")
@token_required
def get_resource_quiz(resource_id, quiz_kind):
    if quiz_kind not in QUIZ_TYPES:
        return jsonify({"error": "Questionário não encontrado."}), 404

    try:
        resource = _published_resource(resource_id)
        if resource is None:
            return jsonify({"error": "Recurso não encontrado."}), 404

        context = _learning_context(resource, g.authenticated_user_id)
        if context is None:
            return jsonify({"error": "Os questionários deste recurso ainda não estão disponíveis."}), 409
        if quiz_kind == "final" and not (
            context["diagnostic_completed"] and context["content_completed"]
        ):
            return jsonify(
                {"error": "Conclua o conteúdo do recurso antes do questionário final."}
            ), 403

        quiz = context["quizzes"][quiz_kind]
        questions = (
            db.session.query(Question)
            .join(Qastate, Question.qastate_id == Qastate.id)
            .filter(Question.quiz_id == quiz.id, PUBLISHED)
            .order_by(Question.id.asc())
            .all()
        )
        if not questions:
            return jsonify({"error": "O questionário ainda não tem perguntas publicadas."}), 409

        answers = (
            db.session.query(Answer)
            .join(Qastate, Answer.qastate_id == Qastate.id)
            .filter(
                Answer.question_id.in_([question.id for question in questions]),
                PUBLISHED,
            )
            .order_by(Answer.id.asc())
            .all()
        )
        answers_by_question = {}
        for answer in answers:
            answers_by_question.setdefault(answer.question_id, []).append(
                {"id": answer.id, "answer": answer.answer}
            )
        if any(not answers_by_question.get(question.id) for question in questions):
            return jsonify(
                {"error": "O questionário contém perguntas sem respostas publicadas."}
            ), 409
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception(
            "Erro ao carregar o questionário do recurso %s.", resource_id
        )
        return jsonify({"error": "Não foi possível carregar o questionário."}), 500

    return jsonify(
        {
            "quiz": {
                "id": quiz.id,
                "type": QUIZ_TYPES[quiz_kind],
                "name": quiz.name,
                "questions": [
                    {
                        "id": question.id,
                        "title": question.title,
                        "answers": answers_by_question[question.id],
                    }
                    for question in questions
                ],
            }
        }
    ), 200


@learning_bp.post("/resources/<int:resource_id>/levels/<int:level_id>/complete")
@token_required
def complete_resource_level(resource_id, level_id):
    try:
        resource = _published_resource(resource_id)
        if resource is None:
            return jsonify({"error": "Recurso não encontrado."}), 404

        context = _learning_context(resource, g.authenticated_user_id)
        if context is None:
            return jsonify({"error": "Os questionários deste recurso ainda não estão disponíveis."}), 409
        if not context["diagnostic_completed"]:
            return jsonify(
                {"error": "Responda ao questionário de diagnóstico para desbloquear o conteúdo."}
            ), 403

        level = next((item for item in context["levels"] if item.id == level_id), None)
        if level is None:
            return jsonify({"error": "Nível não encontrado."}), 404
        if context["resource_user"] and context["resource_user"].completed:
            return jsonify({"status": "completed"}), 200

        index = context["levels"].index(level)
        if any(
            context["progress"].get(previous.id, Decimal("0")) < Decimal("100")
            for previous in context["levels"][:index]
        ):
            return jsonify({"error": "Conclua os níveis anteriores primeiro."}), 409

        level_progress = ResourcelevelUser.query.filter_by(
            user_id=g.authenticated_user_id,
            resourcelevel_id=level.id,
        ).first()
        if level_progress is None:
            level_progress = ResourcelevelUser(
                user_id=g.authenticated_user_id,
                resourcelevel_id=level.id,
                progress=Decimal("100.00"),
            )
            db.session.add(level_progress)
        else:
            level_progress.progress = Decimal("100.00")

        resource_user = context["resource_user"]
        if resource_user is None:
            resource_user = ResourceUser(
                user_id=g.authenticated_user_id,
                resource_id=resource.id,
                started_at=datetime.now(),
            )
            db.session.add(resource_user)
        elif resource_user.started_at is None:
            resource_user.started_at = datetime.now()

        completed = all(
            previous.id == level.id
            or context["progress"].get(previous.id, Decimal("0")) >= Decimal("100")
            for previous in context["levels"]
        )
        if completed:
            resource_user.completed = True
            resource_user.completed_at = resource_user.completed_at or datetime.now()
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception(
            "Erro ao guardar o progresso do recurso %s.", resource_id
        )
        return jsonify({"error": "Não foi possível guardar o progresso do recurso."}), 500

    return jsonify({"status": "completed" if completed else "available"}), 200


@learning_bp.post("/resources/<int:resource_id>/quizzes/<quiz_kind>")
@token_required
def submit_resource_quiz(resource_id, quiz_kind):
    if quiz_kind not in QUIZ_TYPES:
        return jsonify({"error": "Questionário não encontrado."}), 404

    data = request.get_json(silent=True)
    submitted_answers = data.get("answers") if isinstance(data, dict) else None
    if not isinstance(submitted_answers, list):
        return jsonify({"error": "Indique as respostas do questionário."}), 400

    try:
        resource = _published_resource(resource_id)
        if resource is None:
            return jsonify({"error": "Recurso não encontrado."}), 404

        context = _learning_context(resource, g.authenticated_user_id)
        if context is None:
            return jsonify({"error": "Os questionários deste recurso ainda não estão disponíveis."}), 409
        if quiz_kind == "final" and not (
            context["diagnostic_completed"] and context["content_completed"]
        ):
            return jsonify(
                {"error": "Conclua o conteúdo do recurso antes do questionário final."}
            ), 403

        quiz = context["quizzes"][quiz_kind]
        questions = (
            db.session.query(Question)
            .join(Qastate, Question.qastate_id == Qastate.id)
            .filter(Question.quiz_id == quiz.id, PUBLISHED)
            .order_by(Question.id.asc())
            .all()
        )
        question_ids = {question.id for question in questions}
        if not question_ids:
            return jsonify({"error": "O questionário ainda não tem perguntas publicadas."}), 409
        if len(submitted_answers) != len(question_ids):
            return jsonify({"error": "Responda a todas as perguntas."}), 400

        selections = {}
        for item in submitted_answers:
            if (
                not isinstance(item, dict)
                or isinstance(item.get("question_id"), bool)
                or not isinstance(item.get("question_id"), int)
                or isinstance(item.get("answer_id"), bool)
                or not isinstance(item.get("answer_id"), int)
            ):
                return jsonify({"error": "As respostas indicadas são inválidas."}), 400
            question_id = item["question_id"]
            answer_id = item["answer_id"]
            if question_id in selections:
                return jsonify({"error": "Cada pergunta só pode ter uma resposta."}), 400
            selections[question_id] = answer_id
        if set(selections) != question_ids:
            return jsonify(
                {"error": "As respostas não correspondem às perguntas do questionário."}
            ), 400

        answers = (
            db.session.query(Answer)
            .join(Qastate, Answer.qastate_id == Qastate.id)
            .filter(
                Answer.question_id.in_(question_ids),
                Answer.id.in_(selections.values()),
                PUBLISHED,
            )
            .all()
        )
        answers_by_id = {answer.id: answer for answer in answers}
        if any(
            answer_id not in answers_by_id
            or answers_by_id[answer_id].question_id != question_id
            for question_id, answer_id in selections.items()
        ):
            return jsonify(
                {"error": "Uma ou mais respostas não pertencem às perguntas indicadas."}
            ), 400

        correct_count = sum(
            answers_by_id[selections[question_id]].correct
            for question_id in question_ids
        )
        grade = round(correct_count * 100 / len(question_ids), 2)
        attempt = QuizUser(
            user_id=g.authenticated_user_id,
            quiz_id=quiz.id,
            grade=grade,
        )
        db.session.add(attempt)
        db.session.flush()
        db.session.add_all(
            [
                QuizUserAnswer(
                    quiz_user_id=attempt.id,
                    question_id=question_id,
                    answer_id=answer_id,
                )
                for question_id, answer_id in selections.items()
            ]
        )

        if quiz_kind == "diagnostic":
            resource_user = context["resource_user"]
            if resource_user is None:
                db.session.add(
                    ResourceUser(
                        user_id=g.authenticated_user_id,
                        resource_id=resource.id,
                        started_at=datetime.now(),
                    )
                )
            elif resource_user.started_at is None:
                resource_user.started_at = datetime.now()

        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception(
            "Erro ao guardar as respostas do questionário %s.", resource_id
        )
        return jsonify({"error": "Não foi possível guardar as respostas do questionário."}), 500

    return jsonify(
        {
            "result": {
                "quiz_type": QUIZ_TYPES[quiz_kind],
                "grade": grade,
                "correct_answers": correct_count,
                "total_questions": len(question_ids),
            }
        }
    ), 201
