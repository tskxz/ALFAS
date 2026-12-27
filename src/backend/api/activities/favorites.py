from flask import Blueprint, g, jsonify
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from api.auth.authorization import token_required
from db import db
from models import Activity, ActivityUser, Healtharea


activity_favorites_bp = Blueprint("activity_favorites", __name__)


def _activity_payload(activity, healtharea_title=None):
    return {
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


@activity_favorites_bp.post("/activities/<int:activity_id>/favorite")
@token_required
def add_activity_favorite(activity_id):
    try:
        activity = db.session.get(Activity, activity_id)
        if activity is None:
            return jsonify({"error": "Atividade não encontrada."}), 404

        favorite = ActivityUser.query.filter_by(
            user_id=g.authenticated_user_id,
            activity_id=activity_id,
        ).first()
        if favorite is not None:
            return jsonify({"favorite": _activity_payload(activity)}), 200

        db.session.add(ActivityUser(
            user_id=g.authenticated_user_id,
            activity_id=activity_id,
        ))
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "A atividade já está nos favoritos."}), 409
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Não foi possível adicionar a atividade aos favoritos."}), 500

    return jsonify({"favorite": _activity_payload(activity)}), 201


@activity_favorites_bp.delete("/activities/<int:activity_id>/favorite")
@token_required
def remove_activity_favorite(activity_id):
    try:
        favorite = ActivityUser.query.filter_by(
            user_id=g.authenticated_user_id,
            activity_id=activity_id,
        ).first()
        if favorite is None:
            return jsonify({"error": "A atividade não está nos favoritos."}), 404

        db.session.delete(favorite)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Não foi possível remover a atividade dos favoritos."}), 500
    return "", 204


@activity_favorites_bp.get("/users/me/favorite-activities")
@token_required
def list_activity_favorites():
    try:
        rows = (
            db.session.query(ActivityUser, Activity, Healtharea.title)
            .join(Activity, Activity.id == ActivityUser.activity_id)
            .outerjoin(Healtharea, Healtharea.id == Activity.healtharea_id)
            .filter(ActivityUser.user_id == g.authenticated_user_id)
            .order_by(Activity.id.asc())
            .all()
        )
    except SQLAlchemyError:
        return jsonify({"error": "Não foi possível listar as atividades favoritas."}), 500

    return jsonify({
        "items": [
            _activity_payload(activity, healtharea_title)
            for _, activity, healtharea_title in rows
        ]
    }), 200
