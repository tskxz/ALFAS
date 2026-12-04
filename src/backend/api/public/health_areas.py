from flask import Blueprint, jsonify

from api.public import SQLAlchemyError, handle_public_db_error, is_published_filter
from db import db
from models import Healtharea, Resourcestate

health_areas_bp = Blueprint("public_health_areas", __name__)


@health_areas_bp.get("/health-areas")
def get_public_health_areas():
    try:
        areas = (
            db.session.query(Healtharea)
            .join(Resourcestate, Healtharea.resourcestate_id == Resourcestate.id)
            .filter(is_published_filter())
            .order_by(Healtharea.id.asc())
            .all()
        )
    except SQLAlchemyError:
        return handle_public_db_error("áreas de saúde")

    items = [
        {
            "id": area.id,
            "title": area.title,
            "subtitle": area.subtitle,
            "description": area.description,
            "icon": area.icon,
        }
        for area in areas
    ]
    return jsonify({"items": items}), 200
