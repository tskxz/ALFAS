import sys
import unittest
from datetime import date, datetime
from pathlib import Path

from flask import Flask

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from api.auth.tokens import create_access_token
from api.users.profile import users_bp
import api.users.completed_resources  # noqa: F401
from db import db
from models import Resource, ResourceUser, RevokedToken, User


class CompletedResourcesTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI="sqlite://",
            JWT_SECRET_KEY="test-jwt-secret-that-is-at-least-32-bytes",
        )
        db.init_app(self.app)
        self.app.register_blueprint(users_bp, url_prefix="/api/users")
        self.client = self.app.test_client()

        with self.app.app_context():
            db.metadata.create_all(
                bind=db.engine,
                tables=[
                    User.__table__,
                    Resource.__table__,
                    ResourceUser.__table__,
                    RevokedToken.__table__,
                ],
            )
            db.session.add_all([self._user(1), self._user(2)])
            db.session.add_all([self._resource(10, "Sono"), self._resource(11, "Stress")])
            db.session.add_all([
                ResourceUser(id=1, user_id=1, resource_id=10, completed=True,
                             completed_at=datetime(2026, 12, 1), certificate_code="C-1"),
                ResourceUser(id=2, user_id=1, resource_id=11, completed=False),
            ])
            db.session.commit()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.engine.dispose()

    @staticmethod
    def _user(user_id):
        return User(id=user_id, name="Utilizador", gender_id=1, schoolyear_id=1,
                    birth_date=date(2000, 1, 1), email=f"u{user_id}@example.pt",
                    password="hashed-password", userstate_id=1)

    @staticmethod
    def _resource(resource_id, name):
        return Resource(id=resource_id, name=name, healtharea_id=1,
                        resourcetype_id=1, resourcestate_id=1)

    def _auth(self, user_id, *roles):
        with self.app.app_context():
            token = create_access_token(user_id, roles)
        return {"Authorization": f"Bearer {token}"}

    def test_own_user_gets_only_completed(self):
        r = self.client.get("/api/users/1/completed-resources", headers=self._auth(1, "User"))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["total"], 1)
        self.assertEqual(r.get_json()["resources"][0]["certificate_code"], "C-1")

    def test_admin_can_view_other_user(self):
        r = self.client.get("/api/users/1/completed-resources", headers=self._auth(2, "Admin"))
        self.assertEqual(r.status_code, 200)

    def test_other_user_is_forbidden(self):
        r = self.client.get("/api/users/1/completed-resources", headers=self._auth(2, "User"))
        self.assertEqual(r.status_code, 403)

    def test_without_token_is_unauthorized(self):
        r = self.client.get("/api/users/1/completed-resources")
        self.assertEqual(r.status_code, 401)

    def test_unknown_user_returns_404(self):
        r = self.client.get("/api/users/999/completed-resources", headers=self._auth(2, "Admin"))
        self.assertEqual(r.status_code, 404)


if __name__ == "__main__":
    unittest.main()
