from flask import Blueprint, jsonify
from sqlalchemy.exc import SQLAlchemyError

from db import db
from models import Schoolyear

schoolyears_bp = Blueprint('schoolyears', __name__)

@schoolyears_bp.get("/schoolyears")
def get_schoolyears():
    try:
        schoolyear_names = (
            "1.º ano", "2.º ano", "3.º ano", "4.º ano", "5.º ano", "6.º ano",
            "7.º ano", "8.º ano", "9.º ano", "10.º ano", "11.º ano", "12.º ano",
            "Licenciatura", "Mestrado", "CTeSP",
        )
        for schoolyear_name in schoolyear_names:
            existing = Schoolyear.query.filter(
                db.func.lower(Schoolyear.schoolyear) == schoolyear_name.lower()
            ).first()
            if existing is None:
                db.session.add(Schoolyear(schoolyear=schoolyear_name))
        db.session.commit()

        schoolyears = Schoolyear.query.order_by(Schoolyear.id).all()
        return jsonify([
            {"id": schoolyear.id, "schoolyear": schoolyear.schoolyear}
            for schoolyear in schoolyears
        ])
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Não foi possível carregar os anos de escolaridade."}), 500