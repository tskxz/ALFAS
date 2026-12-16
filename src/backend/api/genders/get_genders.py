from flask import Blueprint, jsonify
from sqlalchemy.exc import SQLAlchemyError

from models import Gender

genders_bp = Blueprint("genders", __name__)


@genders_bp.get("/genders")
def get_genders():
    try:
        genders = Gender.query.order_by(Gender.id).all()
        return jsonify([
            {"id": gender.id, "gender": gender.gender}
            for gender in genders
        ])
    except SQLAlchemyError:
        return jsonify({"error": "Não foi possível carregar os géneros."}), 500