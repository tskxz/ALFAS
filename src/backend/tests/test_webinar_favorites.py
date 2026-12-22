import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from flask import Flask

from api.auth.tokens import create_access_token
from api.resources import favorites_bp
from db import db
from models import (
    Gender,
    Healtharea,
    Resource,
    ResourceUser,
    Resourcestate,
    Resourcetype,
    RevokedToken,
    Schoolyear,
    User,
    Userstate,
)


class ResourceFavoriteTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI="sqlite://",
            JWT_SECRET_KEY="test-jwt-secret-that-is-at-least-32-bytes",
        )
        db.init_app(self.app)
        self.app.register_blueprint(favorites_bp, url_prefix="/api")
        self.tables = [
            Gender.__table__,
            Schoolyear.__table__,
            Userstate.__table__,
            User.__table__,
            Resourcestate.__table__,
            Resourcetype.__table__,
            Healtharea.__table__,
            Resource.__table__,
            ResourceUser.__table__,
            RevokedToken.__table__,
        ]
        with self.app.app_context():
            db.metadata.create_all(bind=db.engine, tables=self.tables)
            gender = Gender(gender="Outro")
            schoolyear = Schoolyear(schoolyear="10.º ano")
            userstate = Userstate(state="Ativo")
            state = Resourcestate(state="Publicado")
            webinar_type = Resourcetype(type="Webinar")
            workshop_type = Resourcetype(type="Workshop")
            db.session.add_all([
                gender, schoolyear, userstate, state,
                webinar_type, workshop_type,
            ])
            db.session.flush()
            healtharea = Healtharea(title="Saúde Mental", resourcestate_id=state.id)
            db.session.add(healtharea)
            db.session.flush()
            webinar = Resource(
                id=10,
                name="Webinar sobre sono",
                healtharea_id=healtharea.id,
                resourcetype_id=webinar_type.id,
                resourcestate_id=state.id,
            )
            workshop = Resource(
                id=11,
                name="Workshop sobre stress",
                healtharea_id=healtharea.id,
                resourcetype_id=workshop_type.id,
                resourcestate_id=state.id,
            )
            db.session.add_all([webinar, workshop])
            for user_id in (1, 2):
                db.session.add(User(
                    id=user_id,
                    name=f"Utilizador {user_id}",
                    gender_id=gender.id,
                    schoolyear_id=schoolyear.id,
                    birth_date=date(2000, 1, 1),
                    email=f"user{user_id}@example.pt",
                    password="hashed",
                    userstate_id=userstate.id,
                ))
            db.session.commit()
            self.webinar_id = webinar.id
            self.workshop_id = workshop.id
        self.client = self.app.test_client()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.metadata.drop_all(bind=db.engine, tables=self.tables)
            db.engine.dispose()

    def _headers(self, user_id):
        with self.app.app_context():
            token = create_access_token(user_id, ["Registado"])
        return {"Authorization": f"Bearer {token}"}

    def test_add_list_remove_and_isolate_favorites(self):
        headers = self._headers(1)
        add = self.client.post(
            f"/api/resources/{self.webinar_id}/favorite",
            headers=headers,
        )
        self.assertEqual(add.status_code, 201)
        duplicate = self.client.post(
            f"/api/resources/{self.webinar_id}/favorite",
            headers=headers,
        )
        self.assertEqual(duplicate.status_code, 200)

        listed = self.client.get(
            "/api/users/me/favorite-resources",
            headers=headers,
        )
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(listed.get_json()["items"][0]["id"], self.webinar_id)

        other_user = self._headers(2)
        other_list = self.client.get(
            "/api/users/me/favorite-resources",
            headers=other_user,
        )
        self.assertEqual(other_list.get_json()["items"], [])

        removed = self.client.delete(
            f"/api/resources/{self.webinar_id}/favorite",
            headers=headers,
        )
        self.assertEqual(removed.status_code, 204)
        listed_after = self.client.get(
            "/api/users/me/favorite-resources",
            headers=headers,
        )
        self.assertEqual(listed_after.get_json()["items"], [])

    def test_requires_authentication_and_existing_resource(self):
        self.assertEqual(
            self.client.post(
                f"/api/resources/{self.webinar_id}/favorite"
            ).status_code,
            401,
        )
        headers = self._headers(1)
        self.assertEqual(
            self.client.post(
                "/api/resources/999/favorite",
                headers=headers,
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.post(
                f"/api/resources/{self.workshop_id}/favorite",
                headers=headers,
            ).status_code,
            201,
        )


if __name__ == "__main__":
    unittest.main()
