from flask import Blueprint, current_app, jsonify
from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError

from api.public import is_published_filter
from db import db
from models import Resource, ResourceUser, Resourcestate

metrics_bp = Blueprint("metrics", __name__)


@metrics_bp.get("/resources-overview")
def get_resources_overview():
    published_resources = (
        select(func.count(Resource.id))
        .join(Resourcestate, Resource.resourcestate_id == Resourcestate.id)
        .where(is_published_filter())
        .scalar_subquery()
    )
    registrations = select(func.count(ResourceUser.id)).scalar_subquery()

    try:
        counts = db.session.execute(
            select(
                published_resources.label("published_resources"),
                registrations.label("registrations"),
            )
        ).one()
    except SQLAlchemyError:
        current_app.logger.exception("Erro ao consultar as métricas de recursos.")
        return jsonify({"error": "Não foi possível carregar as métricas de recursos."}), 500

    return jsonify(
        {
            "published_resources": counts.published_resources,
            "registrations": counts.registrations,
        }
    ), 200
