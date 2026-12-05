from flask import current_app, jsonify
from sqlalchemy.exc import SQLAlchemyError

from db import db
from models import Resourcestate

PUBLISHED_STATE = "publicado"


def is_published_filter():
    return db.func.lower(db.func.trim(Resourcestate.state)) == PUBLISHED_STATE


def handle_public_db_error(resource_label: str):
    current_app.logger.exception("Erro ao carregar %s públicas.", resource_label)
    return jsonify({"error": f"Não foi possível carregar as {resource_label}."}), 500


__all__ = [
    "PUBLISHED_STATE",
    "SQLAlchemyError",
    "handle_public_db_error",
    "is_published_filter",
]
