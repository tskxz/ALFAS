import sys
import unittest
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from flask import Flask

from api.activities import activity_favorites_bp
from api.auth.tokens import create_access_token
from db import db
from models import (
    Activity,
    ActivityUser,
    Gender,
    Healtharea,
    Resourcestate,
    RevokedToken,
    Schoolyear,
    User,
    Userstate,
)


class ActivityFavoriteTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI="sqlite://",
            JWT_SECRET_KEY="test-jwt-secret-that-is-at-least-32-bytes",
        )
        db.init_app(self.app)
        self.app.register_blueprint(activity_favorites_bp, url_prefix="/api")
        self.tables = [
            Gender.__table__,
            Schoolyear.__table__,
            Userstate.__table__,
            User.__table__,
            Resourcestate.__table__,
            Healtharea.__table__,
            Activity.__table__,
            ActivityUser.__table__,
            RevokedToken.__table__,
        ]
        with self.app.app_context():
            db.metadata.create_all(bind=db.engine, tables=self.tables)
            gender = Gender(gender="Outro")
            schoolyear = Schoolyear(schoolyear="10.º ano")
            userstate = Userstate(state="Ativo")
            resource_state = Resourcestate(state="Publicado")
            db.session.add_all([gender, schoolyear, userstate, resource_state])
            db.session.flush()
            healtharea = Healtharea(
                title="Saúde Mental",
                resourcestate_id=resource_state.id,
            )
            db.session.add(healtharea)
            db.session.flush()
            activity = Activity(
                id=10,
                title="Webinar sobre sono",
                description="Uma conversa sobre descanso.",
                activity_type="Webinar",
                activity_datetime=datetime(2027, 1, 19, 17, 30),
                url="https://example.com/webinar",
                healtharea_id=healtharea.id,
                resourcestate_id=resource_state.id,
            )
            db.session.add(activity)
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
            self.activity_id = activity.id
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
            f"/api/activities/{self.activity_id}/favorite",
            headers=headers,
        )
        self.assertEqual(add.status_code, 201)
        self.assertEqual(add.get_json()["favorite"]["title"], "Webinar sobre sono")

        duplicate = self.client.post(
            f"/api/activities/{self.activity_id}/favorite",
            headers=headers,
        )
        self.assertEqual(duplicate.status_code, 200)

        listed = self.client.get(
            "/api/users/me/favorite-activities",
            headers=headers,
        )
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(listed.get_json()["items"][0]["id"], self.activity_id)
        self.assertEqual(
            listed.get_json()["items"][0]["healtharea_title"],
            "Saúde Mental",
        )

        other_user = self.client.get(
            "/api/users/me/favorite-activities",
            headers=self._headers(2),
        )
        self.assertEqual(other_user.get_json()["items"], [])

        removed = self.client.delete(
            f"/api/activities/{self.activity_id}/favorite",
            headers=headers,
        )
        self.assertEqual(removed.status_code, 204)
        listed_after = self.client.get(
            "/api/users/me/favorite-activities",
            headers=headers,
        )
        self.assertEqual(listed_after.get_json()["items"], [])

    def test_requires_authentication_and_existing_activity(self):
        self.assertEqual(
            self.client.post(f"/api/activities/{self.activity_id}/favorite").status_code,
            401,
        )
        self.assertEqual(
            self.client.post(
                "/api/activities/999/favorite",
                headers=self._headers(1),
            ).status_code,
            404,
        )


if __name__ == "__main__":
    unittest.main()
