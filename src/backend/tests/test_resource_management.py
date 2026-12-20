import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from flask import Flask

from api.auth.tokens import create_access_token
from api.resources import resources_bp, resourcelevels_bp
from db import db
from models import (
    Gender,
    Healtharea,
    Qastate,
    Quiz,
    QuizUser,
    Quiztype,
    Resource,
    Resourcelevel,
    ResourcelevelUser,
    ResourceUser,
    Resourcestate,
    Resourcetype,
    RevokedToken,
    Schoolyear,
    User,
    Userstate,
)


class ResourceManagementTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI="sqlite://",
            JWT_SECRET_KEY="test-jwt-secret-that-is-at-least-32-bytes",
        )
        db.init_app(self.app)
        self.app.register_blueprint(resources_bp, url_prefix="/api")
        self.app.register_blueprint(resourcelevels_bp, url_prefix="/api")
        self.tables = [
            Gender.__table__,
            Schoolyear.__table__,
            Userstate.__table__,
            User.__table__,
            Resourcestate.__table__,
            Resourcetype.__table__,
            Healtharea.__table__,
            Resource.__table__,
            Resourcelevel.__table__,
            ResourceUser.__table__,
            ResourcelevelUser.__table__,
            Quiztype.__table__,
            Qastate.__table__,
            Quiz.__table__,
            QuizUser.__table__,
            RevokedToken.__table__,
        ]
        with self.app.app_context():
            db.metadata.create_all(bind=db.engine, tables=self.tables)
            self.gender = Gender(gender="Outro")
            self.schoolyear = Schoolyear(schoolyear="10.º ano")
            self.userstate = Userstate(state="Ativo")
            self.resource_state = Resourcestate(state="Rascunho")
            self.published_state = Resourcestate(state="Publicado")
            self.resource_type = Resourcetype(type="Curso")
            self.healtharea = Healtharea(
                title="Saúde Mental",
                resourcestate_id=1,
            )
            db.session.add_all(
                [
                    self.gender,
                    self.schoolyear,
                    self.userstate,
                    self.resource_state,
                    self.published_state,
                    self.resource_type,
                ]
            )
            db.session.flush()
            self.healtharea.resourcestate_id = self.resource_state.id
            db.session.add(self.healtharea)
            db.session.commit()
            self.gender_id = self.gender.id
            self.schoolyear_id = self.schoolyear.id
            self.userstate_id = self.userstate.id
            self.resource_state_id = self.resource_state.id
            self.published_state_id = self.published_state.id
            self.resource_type_id = self.resource_type.id
            self.healtharea_id = self.healtharea.id
        self.client = self.app.test_client()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.metadata.drop_all(bind=db.engine, tables=self.tables)
            db.engine.dispose()

    def _headers(self, *roles):
        with self.app.app_context():
            token = create_access_token(42, list(roles))
        return {"Authorization": f"Bearer {token}"}

    def _resource_payload(self):
        with self.app.app_context():
            return {
                "name": "Curso de teste",
                "description": "Descrição",
                "healtharea_id": self.healtharea_id,
                "resourcetype_id": self.resource_type_id,
                "resourcestate_id": self.resource_state_id,
            }

    def _create_resource(self):
        return self.client.post(
            "/api/resources",
            headers=self._headers("Manager"),
            json=self._resource_payload(),
        )

    def test_resource_crud(self):
        headers = self._headers("Manager")
        created = self.client.post(
            "/api/resources",
            headers=headers,
            json=self._resource_payload(),
        )
        self.assertEqual(created.status_code, 201)
        resource_id = created.get_json()["resource"]["id"]
        created_resource = created.get_json()["resource"]
        self.assertEqual(
            created_resource["healtharea"],
            {"id": self.healtharea_id, "title": "Saúde Mental"},
        )
        self.assertEqual(
            created_resource["resourcetype"],
            {"id": self.resource_type_id, "type": "Curso"},
        )
        self.assertEqual(
            created_resource["resourcestate"],
            {"id": self.resource_state_id, "state": "Rascunho"},
        )

        listed = self.client.get("/api/resources", headers=headers)
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(listed.get_json()["items"][0]["id"], resource_id)

        fetched = self.client.get(f"/api/resources/{resource_id}", headers=headers)
        self.assertEqual(fetched.status_code, 200)

        updated = self.client.patch(
            f"/api/resources/{resource_id}",
            headers=headers,
            json={"name": "Nome atualizado"},
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.get_json()["resource"]["name"], "Nome atualizado")

        deleted = self.client.delete(
            f"/api/resources/{resource_id}",
            headers=headers,
        )
        self.assertEqual(deleted.status_code, 204)
        self.assertEqual(
            self.client.get(f"/api/resources/{resource_id}", headers=headers).status_code,
            404,
        )

    def test_resources_can_be_filtered_by_level(self):
        headers = self._headers("Manager")
        resource_id = self._create_resource().get_json()["resource"]["id"]
        levels_url = f"/api/resources/{resource_id}/levels"
        for level_number in (1, 2):
            response = self.client.post(
                levels_url,
                headers=headers,
                json={
                    "level": level_number,
                    "title": f"Nível {level_number}",
                    "resourcestate_id": self.resource_state_id,
                },
            )
            self.assertEqual(response.status_code, 201)

        other_resource_id = self._create_resource().get_json()["resource"]["id"]
        response = self.client.post(
            f"/api/resources/{other_resource_id}/levels",
            headers=headers,
            json={
                "level": 1,
                "title": "Só nível 1",
                "resourcestate_id": self.resource_state_id,
            },
        )
        self.assertEqual(response.status_code, 201)

        matching = self.client.get("/api/resources?level=2", headers=headers)
        self.assertEqual(matching.status_code, 200)
        self.assertEqual(
            [resource["id"] for resource in matching.get_json()["items"]],
            [resource_id],
        )
        self.assertEqual(matching.get_json()["items"][0]["level"], 2)

        invalid = self.client.get("/api/resources?level=abc", headers=headers)
        self.assertEqual(invalid.status_code, 400)

    def test_resource_create_rejects_missing_or_invalid_references(self):
        headers = self._headers("Manager")
        missing = self.client.post(
            "/api/resources",
            headers=headers,
            json={"name": "Incomplete"},
        )
        self.assertEqual(missing.status_code, 400)

        invalid_reference = self._resource_payload()
        invalid_reference["healtharea_id"] = 9999
        response = self.client.post(
            "/api/resources",
            headers=headers,
            json=invalid_reference,
        )
        self.assertEqual(response.status_code, 400)

    def test_resource_routes_require_management_role(self):
        unauthorized = self.client.get("/api/resources")
        registered = self.client.get(
            "/api/resources",
            headers=self._headers("Registado"),
        )
        forbidden = self.client.post(
            "/api/resources",
            headers=self._headers("Registado"),
            json=self._resource_payload(),
        )
        self.assertEqual(unauthorized.status_code, 401)
        self.assertEqual(registered.status_code, 200)
        self.assertEqual(forbidden.status_code, 403)

    def test_registered_users_only_see_published_resources_and_levels(self):
        manager_headers = self._headers("Manager")
        draft_resource = self._create_resource().get_json()["resource"]["id"]
        published_payload = self._resource_payload()
        published_payload["resourcestate_id"] = self.published_state_id
        published_resource = self.client.post(
            "/api/resources",
            headers=manager_headers,
            json=published_payload,
        ).get_json()["resource"]["id"]

        draft_level = self.client.post(
            f"/api/resources/{published_resource}/levels",
            headers=manager_headers,
            json={
                "level": 1,
                "title": "Rascunho",
                "resourcestate_id": self.resource_state_id,
            },
        ).get_json()["resourcelevel"]["id"]
        published_level = self.client.post(
            f"/api/resources/{published_resource}/levels",
            headers=manager_headers,
            json={
                "level": 2,
                "title": "Publicado",
                "resourcestate_id": self.published_state_id,
            },
        ).get_json()["resourcelevel"]["id"]

        user_headers = self._headers("Registado")
        listed = self.client.get("/api/resources", headers=user_headers)
        self.assertEqual(
            [item["id"] for item in listed.get_json()["items"]],
            [published_resource],
        )
        self.assertEqual(
            self.client.get(
                f"/api/resources/{draft_resource}",
                headers=user_headers,
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.get(
                f"/api/resources/{published_resource}",
                headers=user_headers,
            ).status_code,
            200,
        )

        levels_url = f"/api/resources/{published_resource}/levels"
        listed_levels = self.client.get(levels_url, headers=user_headers)
        self.assertEqual(
            [item["id"] for item in listed_levels.get_json()["items"]],
            [published_level],
        )
        self.assertEqual(
            self.client.get(
                f"{levels_url}/{draft_level}",
                headers=user_headers,
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.get(
                f"{levels_url}/{published_level}",
                headers=user_headers,
            ).status_code,
            200,
        )

    def test_resource_delete_preserves_registration_and_quiz_history(self):
        headers = self._headers("Admin")
        resource_id = self._create_resource().get_json()["resource"]["id"]

        with self.app.app_context():
            db.session.add(ResourceUser(id=1, user_id=42, resource_id=resource_id))
            db.session.commit()
        blocked_registration = self.client.delete(
            f"/api/resources/{resource_id}",
            headers=headers,
        )
        self.assertEqual(blocked_registration.status_code, 409)

        with self.app.app_context():
            db.session.query(ResourceUser).filter_by(resource_id=resource_id).delete()
            quiztype = Quiztype(type="Diagnóstico")
            qastate = Qastate(state="Publicado")
            user = User(
                id=42,
                name="Utilizador",
                gender_id=self.gender_id,
                schoolyear_id=self.schoolyear_id,
                birth_date=date(2000, 1, 1),
                email="history@example.pt",
                password="hashed",
                userstate_id=self.userstate_id,
            )
            db.session.add_all([quiztype, qastate, user])
            db.session.flush()
            quiz = Quiz(
                id=100,
                name="Quiz",
                resource_id=resource_id,
                quiztype_id=quiztype.id,
                qastate_id=qastate.id,
            )
            db.session.add(quiz)
            db.session.add(
                QuizUser(
                    id=100,
                    user_id=user.id,
                    quiz_id=quiz.id,
                    grade=80,
                )
            )
            db.session.commit()

        blocked_results = self.client.delete(
            f"/api/resources/{resource_id}",
            headers=headers,
        )
        self.assertEqual(blocked_results.status_code, 409)
        with self.app.app_context():
            self.assertIsNotNone(db.session.get(Resource, resource_id))

    def test_resource_level_crud_and_order(self):
        headers = self._headers("Manager")
        resource_id = self._create_resource().get_json()["resource"]["id"]
        create_url = f"/api/resources/{resource_id}/levels"
        first = self.client.post(
            create_url,
            headers=headers,
            json={
                "level": 2,
                "title": "Segundo",
                "resourcestate_id": self.resource_state_id,
            },
        )
        second = self.client.post(
            create_url,
            headers=headers,
            json={
                "level": 1,
                "title": "Primeiro",
                "resourcestate_id": self.resource_state_id,
            },
        )
        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 201)
        first_level = first.get_json()["resourcelevel"]
        self.assertEqual(
            first_level["resource"],
            {"id": resource_id, "name": "Curso de teste"},
        )
        self.assertEqual(
            first_level["resourcestate"],
            {"id": self.resource_state_id, "state": "Rascunho"},
        )
        first_id = first.get_json()["resourcelevel"]["id"]

        listed = self.client.get(create_url, headers=headers)
        self.assertEqual(
            [item["level"] for item in listed.get_json()["items"]],
            [1, 2],
        )

        fetched = self.client.get(
            f"{create_url}/{first_id}",
            headers=headers,
        )
        self.assertEqual(fetched.status_code, 200)
        updated = self.client.patch(
            f"{create_url}/{first_id}",
            headers=headers,
            json={"title": "Título atualizado"},
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.get_json()["resourcelevel"]["title"], "Título atualizado")

        removed = self.client.delete(
            f"{create_url}/{first_id}",
            headers=headers,
        )
        self.assertEqual(removed.status_code, 204)

    def test_level_rejects_duplicate_number_and_preserves_progress(self):
        headers = self._headers("Manager")
        resource_id = self._create_resource().get_json()["resource"]["id"]
        levels_url = f"/api/resources/{resource_id}/levels"
        payload = {
            "level": 1,
            "title": "Primeiro",
            "resourcestate_id": self.resource_state_id,
        }
        created = self.client.post(levels_url, headers=headers, json=payload)
        self.assertEqual(created.status_code, 201)
        level_id = created.get_json()["resourcelevel"]["id"]

        duplicate = self.client.post(levels_url, headers=headers, json=payload)
        self.assertEqual(duplicate.status_code, 409)

        with self.app.app_context():
            user = User(
                id=42,
                name="Utilizador",
                gender_id=self.gender_id,
                schoolyear_id=self.schoolyear_id,
                birth_date=date(2000, 1, 1),
                email="progress@example.pt",
                password="hashed",
                userstate_id=self.userstate_id,
            )
            db.session.add(user)
            db.session.flush()
            db.session.add(
                ResourcelevelUser(
                    id=100,
                    user_id=user.id,
                    resourcelevel_id=level_id,
                    progress=25,
                )
            )
            db.session.commit()

        blocked = self.client.delete(
            f"{levels_url}/{level_id}",
            headers=headers,
        )
        self.assertEqual(blocked.status_code, 409)
        with self.app.app_context():
            self.assertIsNotNone(db.session.get(Resourcelevel, level_id))


if __name__ == "__main__":
    unittest.main()
