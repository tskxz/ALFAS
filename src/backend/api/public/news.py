from flask import Blueprint, jsonify

from api.public import SQLAlchemyError, handle_public_db_error, is_published_filter
from db import db
from models import Healtharea, News, Resourcestate

news_bp = Blueprint("public_news", __name__)


@news_bp.get("/news")
def get_public_news():
    try:
        rows = (
            db.session.query(News, Healtharea.title)
            .join(Resourcestate, News.resourcestate_id == Resourcestate.id)
            .outerjoin(Healtharea, News.healtharea_id == Healtharea.id)
            .filter(is_published_filter())
            .order_by(News.news_date.desc(), News.id.desc())
            .all()
        )
    except SQLAlchemyError:
        return handle_public_db_error("notícias")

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
