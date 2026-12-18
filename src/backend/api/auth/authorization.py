from functools import wraps

import jwt
from flask import current_app, g, jsonify, request
from sqlalchemy.exc import SQLAlchemyError

from api.auth.tokens import decode_access_token, fingerprint_access_token
from db import db
from models import RevokedToken


def _normalize_roles(roles):
    """Normaliza papéis aceites para um conjunto em minúsculas sem espaços."""
    normalized = set()
    for item in roles:
        if isinstance(item, str):
            clean = item.strip().lower()
            if clean:
                normalized.add(clean)
        elif isinstance(item, (list, tuple, set, frozenset)):
            normalized.update(_normalize_roles(item))
        else:
            raise TypeError(
                "Os papéis permitidos em role_required têm de ser strings ou coleções de strings."
            )
    return normalized


def _authenticate_request():
    """
    Valida o cabeçalho Authorization: Bearer <token> e injeta os dados
    do utilizador autenticado em `flask.g`.
    Retorna None em caso de sucesso, ou uma resposta Flask (jsonify, status).
    """
    authorization = request.headers.get("Authorization", "")
    parts = authorization.strip().split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return jsonify({"error": "É necessário um token Bearer válido."}), 401

    token = parts[1]

    try:
        claims = decode_access_token(token)
    except jwt.InvalidTokenError:
        return jsonify({"error": "Token inválido ou expirado."}), 401
    except RuntimeError:
        current_app.logger.exception("A chave JWT não está configurada corretamente.")
        return jsonify({"error": "A autenticação não está configurada."}), 500

    user_id = claims.get("user_id")
    roles = claims.get("roles")
    if (
        not isinstance(user_id, int)
        or isinstance(user_id, bool)
        or user_id <= 0
        or claims.get("sub") != str(user_id)
        or not isinstance(roles, list)
        or not roles
        or any(not isinstance(role, str) or not role.strip() for role in roles)
        or claims.get("role") not in roles
        or not isinstance(claims.get("exp"), (int, float))
        or isinstance(claims.get("exp"), bool)
    ):
        return jsonify({"error": "Token inválido ou expirado."}), 401

    token_hash = fingerprint_access_token(token)
    try:
        if db.session.get(RevokedToken, token_hash):
            return jsonify({"error": "Token inválido ou expirado."}), 401
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Erro ao validar o estado do token.")
        return jsonify({"error": "Não foi possível validar a autenticação."}), 500

    g.authenticated_user_id = user_id
    g.authenticated_role = claims["role"]
    g.authenticated_roles = roles
    g.authenticated_token_hash = token_hash
    g.authenticated_token_expires_at = int(claims["exp"])
    return None


def token_required(view):
    """Exige um token JWT Bearer válido e disponibiliza o utilizador em `flask.g`."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        error_response = _authenticate_request()
        if error_response is not None:
            return error_response
        return view(*args, **kwargs)

    return wrapped


def role_required(*allowed_roles):
    """
    Restringe o acesso a utilizadores autenticados que possuam pelo menos um dos
    papéis indicados (ex.: @role_required(['Admin', 'Manager'])).
    """
    required_roles = _normalize_roles(allowed_roles)
    if not required_roles:
        raise ValueError("Deve indicar pelo menos um papel permitido em role_required.")

    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not hasattr(g, "authenticated_user_id") or not hasattr(
                g, "authenticated_roles"
            ):
                error_response = _authenticate_request()
                if error_response is not None:
                    return error_response

            user_roles = {
                role.strip().lower()
                for role in (getattr(g, "authenticated_roles", None) or [])
                if isinstance(role, str) and role.strip()
            }
            if not (user_roles & required_roles):
                return jsonify(
                    {"error": "Permissões insuficientes para aceder a este recurso."}
                ), 403

            return view(*args, **kwargs)

        return wrapped

    return decorator
