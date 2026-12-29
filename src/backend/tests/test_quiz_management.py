import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from flask import Flask

from api.auth.tokens import create_access_token
from api.quiz import quizzes_bp
from db import db
from models import (
    Answer,
    Gender,
    Healtharea,
    Qastate,
    Question,
    Quiz,
    QuizUser,
    Quiztype,
    Resource,
    Resourcestate,
    Resourcetype,
    RevokedToken,
    Schoolyear,
    User,
    Userstate,
)


class QuizManagementTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI="sqlite://",
            JWT_SECRET_KEY="test-jwt-secret-that-is-at-least-32-bytes",
        )
        db.init_app(self.app)
        self.app.register_blueprint(quizzes_bp, url_prefix="/api")
        self.tables = [
            Gender.__table__,
            Schoolyear.__table__,
            Userstate.__table__,
            User.__table__,
            Resourcestate.__table__,
            Resourcetype.__table__,
            Healtharea.__table__,
            Resource.__table__,
            Quiztype.__table__,
            Qastate.__table__,
            Quiz.__table__,
            Question.__table__,
            Answer.__table__,
            QuizUser.__table__,
            RevokedToken.__table__,
        ]
        with self.app.app_context():
            db.metadata.create_all(bind=db.engine, tables=self.tables)
            self.gender = Gender(gender="Outro")
            self.schoolyear = Schoolyear(schoolyear="10.º ano")
            self.userstate = Userstate(state="Ativo")
            self.resource_state = Resourcestate(state="Publicado")
            self.draft_resource_state = Resourcestate(state="Rascunho")
            self.resource_type = Resourcetype(type="Curso")
            self.quiz_type = Quiztype(type="Final")
            self.published_state = Qastate(state="Publicado")
            self.draft_state = Qastate(state="Rascunho")
            db.session.add_all(
                [
                    self.gender,
                    self.schoolyear,
                    self.userstate,
                    self.resource_state,
                    self.draft_resource_state,
                    self.resource_type,
                    self.quiz_type,
                    self.published_state,
                    self.draft_state,
                ]
            )
            db.session.flush()
            self.healtharea = Healtharea(
                title="Saúde Mental",
                resourcestate_id=self.resource_state.id,
            )
            self.resource = Resource(
                id=10,
                name="Gerir a Ansiedade",
                healtharea_id=1,
                resourcetype_id=self.resource_type.id,
                resourcestate_id=self.resource_state.id,
            )
            self.draft_resource = Resource(
                id=11,
                name="Recurso em rascunho",
                healtharea_id=1,
                resourcetype_id=self.resource_type.id,
                resourcestate_id=self.draft_resource_state.id,
            )
            self.user = User(
                id=42,
                name="Utilizador de teste",
                gender_id=self.gender.id,
                schoolyear_id=self.schoolyear.id,
                birth_date=date(2000, 1, 1),
                email="quiz-test@example.pt",
                password="hashed",
                userstate_id=self.userstate.id,
            )
            db.session.add_all(
                [self.healtharea, self.resource, self.draft_resource, self.user]
            )
            db.session.commit()
            self.resource_id = self.resource.id
            self.draft_resource_id = self.draft_resource.id
            self.quiz_type_id = self.quiz_type.id
            self.published_state_id = self.published_state.id
            self.draft_state_id = self.draft_state.id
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

    def _payload(self, qastate_id=None, resource_id=None):
        return {
            "name": "Avaliação final",
            "description": "Avaliação do recurso.",
            "resource_id": resource_id or self.resource_id,
            "quiztype_id": self.quiz_type_id,
            "qastate_id": qastate_id or self.published_state_id,
        }

    def _create_quiz(self, headers=None, payload=None):
        return self.client.post(
            "/api/quizzes",
            headers=headers or self._headers("Manager"),
            json=payload or self._payload(),
        )

    def test_quiz_crud(self):
        headers = self._headers("Manager")
        created = self._create_quiz(headers=headers)
        self.assertEqual(created.status_code, 201)
        quiz_id = created.get_json()["quiz"]["id"]
        self.assertEqual(
            created.get_json()["quiz"]["resource"],
            {"id": self.resource_id, "name": "Gerir a Ansiedade"},
        )
        self.assertEqual(
            created.get_json()["quiz"]["quiztype"],
            {"id": self.quiz_type_id, "type": "Final"},
        )
        self.assertEqual(
            created.get_json()["quiz"]["qastate"],
            {"id": self.published_state_id, "state": "Publicado"},
        )

        listed = self.client.get(
            f"/api/quizzes?resource_id={self.resource_id}",
            headers=headers,
        )
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(listed.get_json()["items"][0]["id"], quiz_id)
        self.assertEqual(
            self.client.get(f"/api/quizzes/{quiz_id}", headers=headers).status_code,
            200,
        )

        patched = self.client.patch(
            f"/api/quizzes/{quiz_id}",
            headers=headers,
            json={"name": "Nome atualizado"},
        )
        self.assertEqual(patched.status_code, 200)
        self.assertEqual(patched.get_json()["quiz"]["name"], "Nome atualizado")

        replaced = self.client.put(
            f"/api/quizzes/{quiz_id}",
            headers=headers,
            json=self._payload(),
        )
        self.assertEqual(replaced.status_code, 200)

        deleted = self.client.delete(f"/api/quizzes/{quiz_id}", headers=headers)
        self.assertEqual(deleted.status_code, 204)

    def test_registered_users_only_see_published_quizzes_on_published_resources(self):
        published = self._create_quiz().get_json()["quiz"]["id"]
        draft = self._create_quiz(
            payload=self._payload(qastate_id=self.draft_state_id)
        ).get_json()["quiz"]["id"]
        hidden_resource_quiz = self._create_quiz(
            payload=self._payload(
                resource_id=self.draft_resource_id,
            )
        ).get_json()["quiz"]["id"]

        headers = self._headers("Registado")
        listed = self.client.get("/api/quizzes", headers=headers)
        self.assertEqual(
            [item["id"] for item in listed.get_json()["items"]],
            [published],
        )
        self.assertEqual(
            self.client.get(f"/api/quizzes/{published}", headers=headers).status_code,
            200,
        )
        for quiz_id in (draft, hidden_resource_quiz):
            with self.subTest(quiz_id=quiz_id):
                self.assertEqual(
                    self.client.get(
                        f"/api/quizzes/{quiz_id}",
                        headers=headers,
                    ).status_code,
                    404,
                )

    def test_validation_and_permissions(self):
        headers = self._headers("Manager")
        missing_fields = self.client.post(
            "/api/quizzes",
            headers=headers,
            json={"name": "Incomplete"},
        )
        invalid_resource = self._create_quiz(
            headers=headers,
            payload=self._payload(resource_id=999),
        )
        self.assertEqual(missing_fields.status_code, 400)
        self.assertEqual(invalid_resource.status_code, 400)
        self.assertEqual(
            self.client.get("/api/quizzes").status_code,
            401,
        )
        self.assertEqual(
            self.client.get(
                "/api/quizzes?resource_id=invalid",
                headers=headers,
            ).status_code,
            400,
        )
        self.assertEqual(
            self._create_quiz(headers=self._headers("Registado")).status_code,
            403,
        )

    def test_delete_quiz_removes_results_questions_and_answers(self):
        headers = self._headers("Admin")
        quiz_id = self._create_quiz().get_json()["quiz"]["id"]
        with self.app.app_context():
            question = Question(
                id=1,
                title="Pergunta associada",
                quiz_id=quiz_id,
                qastate_id=self.published_state_id,
            )
            db.session.add(question)
            db.session.flush()
            db.session.add(
                Answer(
                    id=1,
                    answer="Resposta associada",
                    question_id=question.id,
                    correct=True,
                    qastate_id=self.published_state_id,
                )
            )
            db.session.add(
                QuizUser(
                    id=1,
                    user_id=42,
                    quiz_id=quiz_id,
                    grade=85,
                )
            )
            db.session.commit()

        response = self.client.delete(f"/api/quizzes/{quiz_id}", headers=headers)
        self.assertEqual(response.status_code, 204)
        with self.app.app_context():
            self.assertIsNone(db.session.get(Quiz, quiz_id))
            self.assertIsNone(db.session.get(Question, 1))
            self.assertIsNone(db.session.get(Answer, 1))
            self.assertIsNone(db.session.get(QuizUser, 1))


if __name__ == "__main__":
    unittest.main()
