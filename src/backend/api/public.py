from flask import Blueprint, current_app, jsonify
from sqlalchemy.exc import SQLAlchemyError

from db import db
from models import Activity, Healtharea, News, Resourcestate

public_bp = Blueprint("public", __name__)

PUBLISHED_STATE = "publicado"


@public_bp.get("/health-areas")
def get_public_health_areas():
    try:
        areas = (
            db.session.query(Healtharea)
            .join(Resourcestate, Healtharea.resourcestate_id == Resourcestate.id)
            .filter(db.func.lower(db.func.trim(Resourcestate.state)) == PUBLISHED_STATE)
            .order_by(Healtharea.id.asc())
            .all()
        )
    except SQLAlchemyError:
        current_app.logger.exception("Erro ao carregar áreas de saúde públicas.")
        return jsonify({"error": "Não foi possível carregar as áreas de saúde."}), 500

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


@public_bp.get("/news")
def get_public_news():
    try:
        rows = (
            db.session.query(News, Healtharea.title)
            .join(Resourcestate, News.resourcestate_id == Resourcestate.id)
            .outerjoin(Healtharea, News.healtharea_id == Healtharea.id)
            .filter(db.func.lower(db.func.trim(Resourcestate.state)) == PUBLISHED_STATE)
            .order_by(News.news_date.desc(), News.id.desc())
            .all()
        )
    except SQLAlchemyError:
        current_app.logger.exception("Erro ao carregar notícias públicas.")
        return jsonify({"error": "Não foi possível carregar as notícias."}), 500

    items = [
        {
            "id": article.id,
            "title": article.title,
            "description": article.description,
            "author": article.author,
            "news_date": article.news_date.isoformat() if article.news_date else None,
            "healtharea_id": article.healtharea_id,
            "healtharea_title": healtharea_title,
        }
        for article, healtharea_title in rows
    ]
    return jsonify({"items": items}), 200


@public_bp.get("/activities")
def get_public_activities():
    try:
        rows = (
            db.session.query(Activity, Healtharea.title)
            .join(Resourcestate, Activity.resourcestate_id == Resourcestate.id)
            .outerjoin(Healtharea, Activity.healtharea_id == Healtharea.id)
            .filter(db.func.lower(db.func.trim(Resourcestate.state)) == PUBLISHED_STATE)
            .order_by(Activity.activity_datetime.asc(), Activity.id.asc())
            .all()
        )
    except SQLAlchemyError:
        current_app.logger.exception("Erro ao carregar atividades públicas.")
        return jsonify({"error": "Não foi possível carregar as atividades."}), 500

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
