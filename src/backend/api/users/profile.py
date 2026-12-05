from flask import Blueprint, current_app, g, jsonify, request
from sqlalchemy.exc import SQLAlchemyError

from api.auth.authorization import token_required
from db import db
from models import Gender, Schoolyear, User


users_bp = Blueprint("users", __name__)

EDITABLE_FIELDS = {"name", "gender_id", "schoolyear_id", "img_url"}


def _get_profile(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return None

    gender = db.session.get(Gender, user.gender_id)
    schoolyear = db.session.get(Schoolyear, user.schoolyear_id)
    if gender is None or schoolyear is None:
        current_app.logger.error("Dados de catálogo em falta no perfil do utilizador %s.", user_id)
        return None

    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "birth_date": user.birth_date.isoformat(),
        "gender": {"id": gender.id, "name": gender.gender},
        "schoolyear": {"id": schoolyear.id, "name": schoolyear.schoolyear},
        "course_name": user.course_name,
        "img_url": user.img_url,
    }


@users_bp.get("/profile")
@token_required
def get_profile():
    try:
        profile = _get_profile(g.authenticated_user_id)
    except SQLAlchemyError:
        current_app.logger.exception("Erro ao consultar o perfil do utilizador.")
        return jsonify({"error": "Não foi possível carregar o perfil."}), 500

    if profile is None:
        return jsonify({"error": "Perfil do utilizador não encontrado."}), 404
    return jsonify({"profile": profile}), 200


@users_bp.patch("/profile")
@token_required
def update_profile():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Indique os campos do perfil a atualizar."}), 400

    unexpected_fields = set(data) - EDITABLE_FIELDS
    if unexpected_fields:
        return jsonify({"error": "O pedido contém campos que não podem ser alterados."}), 400

    try:
        user = db.session.get(User, g.authenticated_user_id)
        if user is None:
            return jsonify({"error": "Perfil do utilizador não encontrado."}), 404

        updates = {}
        if "name" in data:
            name = data["name"]
            if not isinstance(name, str) or not 2 <= len(name.strip()) <= 255:
                return jsonify({"error": "O nome deve ter entre 2 e 255 caracteres."}), 400
            updates["name"] = name.strip()

        if "gender_id" in data:
            gender_id = data["gender_id"]
            if isinstance(gender_id, bool) or not isinstance(gender_id, int) or gender_id <= 0:
                return jsonify({"error": "Selecione um género válido."}), 400
            gender = db.session.get(Gender, gender_id)
            if gender is None:
                return jsonify({"error": "Selecione um género válido."}), 400
            updates["gender_id"] = gender_id

        if "schoolyear_id" in data:
            schoolyear_id = data["schoolyear_id"]
            if (
                isinstance(schoolyear_id, bool)
                or not isinstance(schoolyear_id, int)
                or schoolyear_id <= 0
            ):
                return jsonify({"error": "Selecione um ano de escolaridade válido."}), 400
            schoolyear = db.session.get(Schoolyear, schoolyear_id)
            if schoolyear is None:
                return jsonify({"error": "Selecione um ano de escolaridade válido."}), 400
            updates["schoolyear_id"] = schoolyear_id

        if "img_url" in data:
            img_url = data["img_url"]
            if img_url is not None and not isinstance(img_url, str):
                return jsonify({"error": "O URL da foto de perfil tem de ser texto."}), 400
            if isinstance(img_url, str):
                img_url = img_url.strip() or None
                if img_url is not None and len(img_url) > 500:
                    return jsonify({"error": "O URL da foto de perfil não pode exceder 500 caracteres."}), 400
            updates["img_url"] = img_url

        for field, value in updates.items():
            setattr(user, field, value)
        db.session.commit()
        profile = _get_profile(user.id)
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Erro ao atualizar o perfil do utilizador.")
        return jsonify({"error": "Não foi possível atualizar o perfil."}), 500

    if profile is None:
        return jsonify({"error": "Perfil do utilizador não encontrado."}), 404
    return jsonify({"profile": profile}), 200
