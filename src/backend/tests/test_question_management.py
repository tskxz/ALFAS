import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from flask import Flask

from api.auth.tokens import create_access_token
from api.questions import questions_bp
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
    Resourcestate,
    Resourcetype,
    Resource,
    RevokedToken,
    Schoolyear,
    User,
    Userstate,
)


class QuestionManagementTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI="sqlite://",
            JWT_SECRET_KEY="test-jwt-secret-that-is-at-least-32-bytes",
        )
        db.init_app(self.app)
        self.app.register_blueprint(questions_bp, url_prefix="/api")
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
            QuizUser.__table__,
            Question.__table__,
            Answer.__table__,
            RevokedToken.__table__,
        ]
        with self.app.app_context():
            db.metadata.create_all(bind=db.engine, tables=self.tables)
            gender = Gender(gender="Outro")
            schoolyear = Schoolyear(schoolyear="10.º ano")
            userstate = Userstate(state="Ativo")
            resource_state = Resourcestate(state="Publicado")
            resource_type = Resourcetype(type="Curso")
            healtharea = Healtharea(title="Saúde Mental", resourcestate_id=1)
            quiz_type = Quiztype(type="Final")
            published = Qastate(state="Publicado")
            draft = Qastate(state="Rascunho")
            db.session.add_all([
                gender, schoolyear, userstate, resource_state,
                resource_type, healtharea, quiz_type, published, draft,
            ])
            db.session.flush()
            healtharea.resourcestate_id = resource_state.id
            resource = Resource(
                id=10,
                name="Gerir a Ansiedade",
                healtharea_id=healtharea.id,
                resourcetype_id=resource_type.id,
                resourcestate_id=resource_state.id,
            )
            quiz = Quiz(
                id=20,
                name="Avaliação final",
                resource_id=10,
                quiztype_id=quiz_type.id,
                qastate_id=published.id,
            )
            db.session.add_all([resource, quiz])
            db.session.commit()
            self.quiz_id = quiz.id
            self.published_state_id = published.id
            self.draft_state_id = draft.id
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

    def _payload(self, state_id=None):
        return {
            "title": "Qual estratégia ajuda a gerir ansiedade?",
            "qastate_id": state_id or self.published_state_id,
        }

    def test_question_crud(self):
        headers = self._headers("Manager")
        url = f"/api/quizzes/{self.quiz_id}/questions"
        created = self.client.post(url, headers=headers, json=self._payload())
        self.assertEqual(created.status_code, 201)
        question_id = created.get_json()["question"]["id"]
        self.assertEqual(created.get_json()["question"]["quiz"]["name"], "Avaliação final")
        self.assertEqual(created.get_json()["question"]["qastate"]["state"], "Publicado")

        listed = self.client.get(url, headers=headers)
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(listed.get_json()["items"][0]["id"], question_id)
        fetched = self.client.get(f"{url}/{question_id}", headers=headers)
        self.assertEqual(fetched.status_code, 200)

        patched = self.client.patch(
            f"{url}/{question_id}",
            headers=headers,
            json={"title": "Texto atualizado"},
        )
        self.assertEqual(patched.status_code, 200)

        deleted = self.client.delete(f"{url}/{question_id}", headers=headers)
        self.assertEqual(deleted.status_code, 204)

    def test_question_get_routes_require_management_role(self):
        manager_headers = self._headers("Manager")
        url = f"/api/quizzes/{self.quiz_id}/questions"
        published = self.client.post(url, headers=manager_headers, json=self._payload())
        draft = self.client.post(
            url,
            headers=manager_headers,
            json=self._payload(self.draft_state_id),
        )
        published_id = published.get_json()["question"]["id"]
        draft_id = draft.get_json()["question"]["id"]
        registered_headers = self._headers("Registado")

        self.assertEqual(self.client.get(url, headers=registered_headers).status_code, 403)
        self.assertEqual(
            self.client.get(f"{url}/{draft_id}", headers=registered_headers).status_code,
            403,
        )
        listed = self.client.get(url, headers=manager_headers)
        self.assertEqual(
            [item["id"] for item in listed.get_json()["items"]],
            [published_id, draft_id],
        )

    def test_registered_users_can_consume_only_published_questions(self):
        manager_headers = self._headers("Manager")
        url = f"/api/quizzes/{self.quiz_id}/questions"
        published = self.client.post(url, headers=manager_headers, json=self._payload())
        draft = self.client.post(
            url,
            headers=manager_headers,
            json=self._payload(self.draft_state_id),
        )
        published_id = published.get_json()["question"]["id"]
        draft_id = draft.get_json()["question"]["id"]
        consumption_url = f"/api/quizzes/{self.quiz_id}/consumption/questions"
        registered_headers = self._headers("Registado")

        listed = self.client.get(consumption_url, headers=registered_headers)
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(
            [item["id"] for item in listed.get_json()["items"]],
            [published_id],
        )
        self.assertEqual(
            self.client.get(
                f"{consumption_url}/{published_id}",
                headers=registered_headers,
            ).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(
                f"{consumption_url}/{draft_id}",
                headers=registered_headers,
            ).status_code,
            404,
        )

    def test_validation_permissions_and_answer_history(self):
        manager_headers = self._headers("Manager")
        url = f"/api/quizzes/{self.quiz_id}/questions"
        created = self.client.post(url, headers=manager_headers, json=self._payload())
        question_id = created.get_json()["question"]["id"]

        invalid = self.client.post(
            url,
            headers=manager_headers,
            json={"title": "Sem referência de estado", "qastate_id": 999},
        )
        self.assertEqual(invalid.status_code, 400)
        duplicated_id = self.client.post(
            url,
            headers=manager_headers,
            json={**self._payload(), "quiz_id": self.quiz_id},
        )
        self.assertEqual(duplicated_id.status_code, 400)
        missing_quiz = self.client.post(
            "/api/quizzes/999/questions",
            headers=manager_headers,
            json=self._payload(),
        )
        self.assertEqual(missing_quiz.status_code, 404)
        self.assertEqual(self.client.get(url).status_code, 401)
        self.assertEqual(
            self.client.post(url, headers=self._headers("Registado"), json=self._payload()).status_code,
            403,
        )

        with self.app.app_context():
            db.session.add(
                Answer(
                    id=1,
                    answer="Praticar respiração",
                    question_id=question_id,
                    correct=True,
                    qastate_id=self.published_state_id,
                )
            )
            db.session.commit()

        updated = self.client.patch(
            f"{url}/{question_id}",
            headers=manager_headers,
            json={"title": "Pergunta atualizada"},
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.get_json()["question"]["title"], "Pergunta atualizada")
        with self.app.app_context():
            self.assertIsNotNone(Answer.query.filter_by(question_id=question_id).first())

        removed = self.client.delete(
            f"{url}/{question_id}",
            headers=manager_headers,
        )
        self.assertEqual(removed.status_code, 204)
        with self.app.app_context():
            self.assertIsNone(Answer.query.filter_by(question_id=question_id).first())
            self.assertIsNone(db.session.get(Question, question_id))

    def test_submissions_prevent_question_edits_and_removal(self):
        manager_headers = self._headers("Manager")
        url = f"/api/quizzes/{self.quiz_id}/questions"
        created = self.client.post(url, headers=manager_headers, json=self._payload())
        question_id = created.get_json()["question"]["id"]

        with self.app.app_context():
            user = User(
                name="Utilizador de teste",
                gender_id=Gender.query.first().id,
                schoolyear_id=Schoolyear.query.first().id,
                birth_date=date(2000, 1, 1),
                email="history-test@example.com",
                password="hashed-test-password",
                userstate_id=Userstate.query.first().id,
            )
            db.session.add(user)
            db.session.flush()
            submission = QuizUser(
                id=1,
                grade=90,
                user_id=user.id,
                quiz_id=self.quiz_id,
            )
            answer = Answer(
                answer="Praticar respiração",
                question_id=question_id,
                correct=True,
                qastate_id=self.published_state_id,
            )
            db.session.add_all([submission, answer])
            db.session.commit()
            submission_id = submission.id
            answer_id = answer.id

        updated = self.client.patch(
            f"{url}/{question_id}",
            headers=manager_headers,
            json={"title": "Pergunta alterada"},
        )
        self.assertEqual(updated.status_code, 409)
        removed = self.client.delete(
            f"{url}/{question_id}",
            headers=manager_headers,
        )
        self.assertEqual(removed.status_code, 409)

        with self.app.app_context():
            self.assertEqual(
                db.session.get(Question, question_id).title,
                self._payload()["title"],
            )
            self.assertIsNotNone(db.session.get(Answer, answer_id))
            self.assertIsNotNone(db.session.get(QuizUser, submission_id))


if __name__ == "__main__":
    unittest.main()
