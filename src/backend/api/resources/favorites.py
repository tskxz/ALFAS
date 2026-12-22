from flask import Blueprint, g, jsonify
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from api.auth.authorization import token_required
from db import db
from models import Resource, ResourceUser, Resourcetype


favorites_bp = Blueprint("webinar_favorites", __name__)


def _get_webinar(resource_id):
    resource = db.session.get(Resource, resource_id)
    if resource is None:
        return None, (jsonify({"error": "Recurso não encontrado."}), 404)
    resource_type = db.session.get(Resourcetype, resource.resourcetype_id)
    if resource_type is None or resource_type.type.strip().lower() != "webinar":
        return None, (jsonify({"error": "O recurso indicado não é um webinar."}), 400)
    return resource, None


@favorites_bp.post("/resources/<int:resource_id>/favorite")
@token_required
def add_favorite(resource_id):
    try:
        resource, error_response = _get_webinar(resource_id)
        if error_response:
            return error_response
        favorite = ResourceUser.query.filter_by(
            user_id=g.authenticated_user_id,
            resource_id=resource_id,
        ).first()
        created = favorite is None
        if favorite is None:
            favorite = ResourceUser(
                user_id=g.authenticated_user_id,
                resource_id=resource_id,
                favorite=True,
            )
            db.session.add(favorite)
        else:
            favorite.favorite = True
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "O webinar já está nos favoritos."}), 409
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Não foi possível adicionar o webinar aos favoritos."}), 500
    return jsonify({
        "favorite": {
            "resource_id": resource.id,
            "name": resource.name,
        }
    }), 201 if created else 200


@favorites_bp.delete("/resources/<int:resource_id>/favorite")
@token_required
def remove_favorite(resource_id):
    try:
        favorite = ResourceUser.query.filter_by(
            user_id=g.authenticated_user_id,
            resource_id=resource_id,
        ).first()
        if favorite is None or not favorite.favorite:
            return jsonify({"error": "O webinar não está nos favoritos."}), 404
        favorite.favorite = False
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Não foi possível remover o webinar dos favoritos."}), 500
    return "", 204


@favorites_bp.get("/users/me/favorite-webinars")
@token_required
def list_favorite_webinars():
    try:
        rows = (
            db.session.query(ResourceUser, Resource)
            .join(Resource, Resource.id == ResourceUser.resource_id)
            .join(Resourcetype, Resourcetype.id == Resource.resourcetype_id)
            .filter(ResourceUser.user_id == g.authenticated_user_id)
            .filter(ResourceUser.favorite.is_(True))
            .filter(db.func.lower(db.func.trim(Resourcetype.type)) == "webinar")
            .order_by(Resource.id.asc())
            .all()
        )
    except SQLAlchemyError:
        return jsonify({"error": "Não foi possível listar os webinars favoritos."}), 500

    return jsonify({
        "items": [
            {
                "id": resource.id,
                "name": resource.name,
                "description": resource.description,
                "img_url": resource.img_url,
                "badge_url": resource.badge_url,
            }
            for _, resource in rows
        ]
    }), 200
