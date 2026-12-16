from flask import Blueprint, jsonify
from sqlalchemy.exc import SQLAlchemyError

from models import Schoolyear

schoolyears_bp = Blueprint("schoolyears", __name__)


@schoolyears_bp.get("/schoolyears")
def get_schoolyears():
    try:
        schoolyears = Schoolyear.query.order_by(Schoolyear.id).all()
        return jsonify([
            {"id": schoolyear.id, "schoolyear": schoolyear.schoolyear}
            for schoolyear in schoolyears
        ])
    except SQLAlchemyError:
        return jsonify({"error": "Não foi possível carregar os anos de escolaridade."}), 500