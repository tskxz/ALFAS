from flask import Blueprint, jsonify

from api.public import SQLAlchemyError, handle_public_db_error, is_published_filter
from db import db
from models import Activity, Healtharea, Resourcestate

activities_bp = Blueprint("public_activities", __name__)


@activities_bp.get("/activities")
def get_public_activities():
    try:
        rows = (
            db.session.query(Activity, Healtharea.title)
            .join(Resourcestate, Activity.resourcestate_id == Resourcestate.id)
            .outerjoin(Healtharea, Activity.healtharea_id == Healtharea.id)
            .filter(is_published_filter())
            .order_by(Activity.activity_datetime.asc(), Activity.id.asc())
            .all()
        )
    except SQLAlchemyError:
        return handle_public_db_error("atividades")

    items = [
        {
            "id": activity.id,
            "title": activity.title,
            "description": activity.description,
            "activity_datetime": (
                activity.activity_datetime.isoformat()
                if activity.activity_datetime
                else None
            ),
            "url": activity.url,
            "healtharea_id": activity.healtharea_id,
            "healtharea_title": healtharea_title,
            "activity_type": activity.activity_type,
        }
        for activity, healtharea_title in rows
    ]
    return jsonify({"items": items}), 200
