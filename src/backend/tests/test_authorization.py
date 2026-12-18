import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import jwt
from flask import Flask, g, jsonify

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from api.auth import role_required, token_required
from api.auth.tokens import create_access_token
from db import db
from models import RevokedToken


class AuthorizationDecoratorsTests(unittest.TestCase):
    JWT_SECRET = "test-jwt-secret-that-is-at-least-32-bytes"

    def setUp(self):
        self.app = Flask(__name__)
        self.app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI="sqlite://",
            JWT_SECRET_KEY=self.JWT_SECRET,
        )
        db.init_app(self.app)
        with self.app.app_context():
            db.metadata.create_all(bind=db.engine, tables=[RevokedToken.__table__])

        @self.app.get("/protected")
        @token_required
        def protected_route():
            return jsonify(
                {
                    "user_id": g.authenticated_user_id,
                    "role": g.authenticated_role,
                    "roles": g.authenticated_roles,
                }
            ), 200

        @self.app.get("/backoffice")
        @token_required
        @role_required(["Admin", "Manager"])
        def backoffice_route():
            return jsonify({"ok": True, "user_id": g.authenticated_user_id}), 200

        @self.app.get("/admin-only")
        @role_required("Admin")
        def admin_only_route():
            return jsonify({"ok": True, "role": g.authenticated_role}), 200

        self.client = self.app.test_client()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.metadata.drop_all(bind=db.engine, tables=[RevokedToken.__table__])
            db.engine.dispose()

    def _make_token(self, user_id=1, roles=("Registado",), secret=None, exp_delta=3600):
        with self.app.app_context():
            if secret is None and exp_delta == 3600:
                return create_access_token(user_id, list(roles))

            now = datetime.now(timezone.utc)
            role_names = sorted(set(roles))
            payload = {
                "sub": str(user_id),
                "user_id": user_id,
                "role": role_names[0],
                "roles": role_names,
                "iat": now,
                "exp": now + timedelta(seconds=exp_delta),
            }
            return jwt.encode(payload, secret or self.JWT_SECRET, algorithm="HS256")

    def test_missing_or_malformed_authorization_header_returns_401(self):
        for header in (None, "", "Token abc", "Bearer", "Bearer   ", "Bearer a b"):
            with self.subTest(header=header):
                headers = {"Authorization": header} if header is not None else {}
                response = self.client.get("/protected", headers=headers)
                self.assertEqual(response.status_code, 401)

    def test_forged_or_expired_token_returns_401(self):
        forged = self._make_token(secret="wrong-secret-that-is-also-at-least-32-bytes")
        expired = self._make_token(exp_delta=-60)

        for token in ("not-a-jwt", forged, expired):
            with self.subTest(token=token[:12]):
                response = self.client.get(
                    "/protected",
                    headers={"Authorization": f"Bearer {token}"},
                )
                self.assertEqual(response.status_code, 401)

    def test_invalid_claims_return_401(self):
        now = datetime.now(timezone.utc)
        bad_payloads = [
            {"sub": "1", "user_id": True, "role": "Admin", "roles": ["Admin"], "iat": now, "exp": now + timedelta(minutes=5)},
            {"sub": "2", "user_id": 1, "role": "Admin", "roles": ["Admin"], "iat": now, "exp": now + timedelta(minutes=5)},
            {"sub": "1", "user_id": 1, "role": "Admin", "roles": ["Registado"], "iat": now, "exp": now + timedelta(minutes=5)},
            {"sub": "1", "user_id": 1, "role": "Admin", "roles": [], "iat": now, "exp": now + timedelta(minutes=5)},
        ]
        for payload in bad_payloads:
            token = jwt.encode(payload, self.JWT_SECRET, algorithm="HS256")
            response = self.client.get(
                "/protected",
                headers={"Authorization": f"Bearer {token}"},
            )
            self.assertEqual(response.status_code, 401)

    def test_token_required_injects_authenticated_user_in_context(self):
        token = self._make_token(user_id=7, roles=("Registado", "Manager"))
        response = self.client.get(
            "/protected",
            headers={"Authorization": f"Bearer {token}"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json(),
            {
                "user_id": 7,
                "role": "Manager",
                "roles": ["Manager", "Registado"],
            },
        )

    def test_role_required_allows_authorized_roles_and_blocks_others_with_403(self):
        for role in ("Admin", "Manager", "admin"):
            with self.subTest(allowed_role=role):
                token = self._make_token(user_id=10, roles=(role,))
                response = self.client.get(
                    "/backoffice",
                    headers={"Authorization": f"Bearer {token}"},
                )
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.get_json(), {"ok": True, "user_id": 10})

        user_token = self._make_token(user_id=11, roles=("Registado",))
        forbidden = self.client.get(
            "/backoffice",
            headers={"Authorization": f"Bearer {user_token}"},
        )
        self.assertEqual(forbidden.status_code, 403)

    def test_role_required_works_without_explicit_token_required(self):
        unauth = self.client.get("/admin-only")
        self.assertEqual(unauth.status_code, 401)

        manager_token = self._make_token(user_id=12, roles=("Manager",))
        forbidden = self.client.get(
            "/admin-only",
            headers={"Authorization": f"Bearer {manager_token}"},
        )
        self.assertEqual(forbidden.status_code, 403)

        admin_token = self._make_token(user_id=13, roles=("Admin",))
        allowed = self.client.get(
            "/admin-only",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        self.assertEqual(allowed.status_code, 200)
        self.assertEqual(allowed.get_json(), {"ok": True, "role": "Admin"})

    def test_role_required_rejects_empty_role_configuration(self):
        with self.assertRaises(ValueError):
            role_required([])


if __name__ == "__main__":
    unittest.main()
