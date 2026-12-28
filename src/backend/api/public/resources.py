from flask import Blueprint, jsonify
from sqlalchemy.exc import SQLAlchemyError

from api.public import handle_public_db_error, is_published_filter
from db import db
from models import Healtharea, Resource, Resourcestate

public_resources_bp = Blueprint("public_resources", __name__)


@public_resources_bp.get("/resources")
def get_public_resources():
    try:
        rows = (
            db.session.query(Resource, Healtharea.title)
            .join(Healtharea, Resource.healtharea_id == Healtharea.id)
            .join(Resourcestate, Resource.resourcestate_id == Resourcestate.id)
            .filter(is_published_filter())
            .order_by(Resource.id.asc())
            .all()
        )
    except SQLAlchemyError:
        return handle_public_db_error("recursos")

    return jsonify(
        {
            "items": [
                {
                    "id": resource.id,
                    "name": resource.name,
                    "description": resource.description,
                    "img_url": resource.img_url,
                    "healtharea_title": healtharea_title,
                }
                for resource, healtharea_title in rows
            ]
        }
    ), 200
