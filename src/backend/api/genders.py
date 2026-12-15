from flask import Blueprint, jsonify
from sqlalchemy.exc import SQLAlchemyError

from db import db
from models import Gender

genders_bp = Blueprint("genders", __name__)


@genders_bp.get("/genders")
def get_genders():
    try:
        for gender_name in ("Feminino", "Masculino", "Outro"):
            existing = Gender.query.filter(db.func.lower(Gender.gender) == gender_name.lower()).first()
            if existing is None:
                db.session.add(Gender(gender=gender_name))
        db.session.commit()

        genders = Gender.query.order_by(Gender.id).all()
        return jsonify([
            {"id": gender.id, "gender": gender.gender}
            for gender in genders
        ])
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Não foi possível carregar os géneros."}), 500
