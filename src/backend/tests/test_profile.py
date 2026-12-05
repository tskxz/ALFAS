import sys
import unittest
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from flask import Flask

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from api.auth.tokens import create_access_token
from api.users.profile import users_bp
from db import db
from models import Gender, Schoolyear, User


class ProfileEndpointTests(unittest.TestCase):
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
        self.user = SimpleNamespace(
            id=42,
            name="Utilizador",
            email="user@example.pt",
            birth_date=date(2000, 1, 2),
            gender_id=1,
            schoolyear_id=2,
            course_name=None,
            img_url=None,
            password="must-not-be-returned",
        )
        self.gender = SimpleNamespace(id=1, gender="Outro")
        self.schoolyear = SimpleNamespace(id=2, schoolyear="10.º ano")
        self.session = Mock()
        self.session.get.side_effect = self.get_model

    def get_model(self, model, identity):
        if model is User and identity == 42:
            return self.user
        if model is Gender and identity == self.gender.id:
            return self.gender
        if model is Schoolyear and identity == self.schoolyear.id:
            return self.schoolyear
        return None

    def auth_headers(self):
        token = create_access_token(42, ["Registado"])
        return {"Authorization": f"Bearer {token}"}

    def test_profile_requires_authentication(self):
        response = self.client.get("/api/users/profile")
        self.assertEqual(response.status_code, 401)

    def test_get_profile_returns_personal_data_without_credentials(self):
        with self.app.app_context(), patch.object(db, "session", self.session):
            response = self.client.get(
                "/api/users/profile", headers=self.auth_headers()
            )

        self.assertEqual(response.status_code, 200)
        profile = response.get_json()["profile"]
        self.assertEqual(profile["id"], 42)
        self.assertEqual(profile["name"], "Utilizador")
        self.assertEqual(profile["gender"], {"id": 1, "name": "Outro"})
        self.assertEqual(profile["schoolyear"], {"id": 2, "name": "10.º ano"})
        self.assertNotIn("password", profile)

    def test_patch_updates_only_allowed_fields_for_authenticated_user(self):
        new_gender = SimpleNamespace(id=3, gender="Feminino")
        new_schoolyear = SimpleNamespace(id=4, schoolyear="12.º ano")

        def get_updated_model(model, identity):
            if model is Gender and identity == 3:
                return new_gender
            if model is Schoolyear and identity == 4:
                return new_schoolyear
            return self.get_model(model, identity)

        self.session.get.side_effect = get_updated_model
        with self.app.app_context(), patch.object(db, "session", self.session):
            response = self.client.patch(
                "/api/users/profile",
                headers=self.auth_headers(),
                json={
                    "name": "Novo Nome",
                    "gender_id": 3,
                    "schoolyear_id": 4,
                    "img_url": " https://example.pt/avatar.png ",
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.user.name, "Novo Nome")
        self.assertEqual(self.user.gender_id, 3)
        self.assertEqual(self.user.schoolyear_id, 4)
        self.assertEqual(self.user.img_url, "https://example.pt/avatar.png")
        self.assertEqual(
            response.get_json()["profile"]["gender"],
            {"id": 3, "name": "Feminino"},
        )
        self.session.commit.assert_called_once_with()

    def test_patch_rejects_fields_outside_profile_contract(self):
        with self.app.app_context(), patch.object(db, "session", self.session):
            response = self.client.patch(
                "/api/users/profile",
                headers=self.auth_headers(),
                json={"password": "NewPassword123"},
            )

        self.assertEqual(response.status_code, 400)
        self.session.commit.assert_not_called()

    def test_patch_rejects_unknown_catalog_ids_without_saving(self):
        with self.app.app_context(), patch.object(db, "session", self.session):
            response = self.client.patch(
                "/api/users/profile",
                headers=self.auth_headers(),
                json={"gender_id": 999},
            )

        self.assertEqual(response.status_code, 400)
        self.session.commit.assert_not_called()


if __name__ == "__main__":
    unittest.main()
