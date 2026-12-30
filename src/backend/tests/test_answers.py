import sys
import unittest
from pathlib import Path

from flask import Flask
from sqlalchemy import event

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from api.answers import answers_bp
from api.auth.tokens import create_access_token
from db import db
from models import Answer, Qastate, Question, Quiz, QuizUser, RevokedToken


class AnswerEndpointsTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI="sqlite://",
            JWT_SECRET_KEY="test-jwt-secret-that-is-at-least-32-bytes",
        )
        db.init_app(self.app)
        self.app.register_blueprint(answers_bp, url_prefix="/api")
        self.client = self.app.test_client()
        self.answer_ids = 10
        event.listen(Answer, "before_insert", self._assign_answer_id)

        with self.app.app_context():
            db.metadata.create_all(
                bind=db.engine,
                tables=[
                    Qastate.__table__, Quiz.__table__, Question.__table__,
                    Answer.__table__, QuizUser.__table__, RevokedToken.__table__,
                ],
            )
            db.session.add_all([
                Qastate(id=1, state="Publicado"),
                Qastate(id=2, state="Rascunho"),
                Quiz(id=1, name="Questionário", resource_id=1, quiztype_id=1, qastate_id=1),
                Quiz(id=2, name="Sem pergunta", resource_id=1, quiztype_id=1, qastate_id=1),
                Question(id=1, title="Pergunta", quiz_id=1, qastate_id=1),
                Question(id=2, title="Outra pergunta", quiz_id=2, qastate_id=1),
                Answer(id=1, answer="Opção A", question_id=1, correct=True, qastate_id=1),
                Answer(id=2, answer="Opção B", question_id=1, correct=False, qastate_id=1),
            ])
            db.session.commit()

    def tearDown(self):
        event.remove(Answer, "before_insert", self._assign_answer_id)
        with self.app.app_context():
            db.session.remove()
            db.engine.dispose()

    def _assign_answer_id(self, mapper, connection, target):
        if target.id is None:
            target.id = self.answer_ids
            self.answer_ids += 1

    def _auth(self, *roles):
        with self.app.app_context():
            token = create_access_token(1, roles)
        return {"Authorization": f"Bearer {token}"}

    def test_manager_can_create_list_get_update_and_delete_answer(self):
        created = self.client.post(
            "/api/questions/1/answers",
            json={"answer": "Opção C", "correct": False, "qastate_id": 2},
            headers=self._auth("Manager"),
        )
        self.assertEqual(created.status_code, 201)
        new_id = created.get_json()["answer"]["id"]
        self.assertFalse(created.get_json()["answer"]["correct"])

        listed = self.client.get("/api/questions/1/answers", headers=self._auth("Manager"))
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(len(listed.get_json()["items"]), 3)
        self.assertIn("correct", listed.get_json()["items"][0])

        fetched = self.client.get(f"/api/answers/{new_id}", headers=self._auth("Administrator"))
        self.assertEqual(fetched.status_code, 200)

        updated = self.client.patch(
            f"/api/answers/{new_id}",
            json={"answer": "Opção C editada", "correct": True},
            headers=self._auth("Admin"),
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.get_json()["answer"]["answer"], "Opção C editada")
        self.assertTrue(updated.get_json()["answer"]["correct"])

        deleted = self.client.delete(f"/api/answers/{new_id}", headers=self._auth("Manager"))
        self.assertEqual(deleted.status_code, 204)
        missing = self.client.get(f"/api/answers/{new_id}", headers=self._auth("Manager"))
        self.assertEqual(missing.status_code, 404)

    def test_answer_management_requires_manager_or_admin(self):
        unauthenticated = self.client.get("/api/questions/1/answers")
        self.assertEqual(unauthenticated.status_code, 401)
        forbidden = self.client.get(
            "/api/questions/1/answers", headers=self._auth("Registado")
        )
        self.assertEqual(forbidden.status_code, 403)

    def test_create_validates_fields_and_references(self):
        path = "/api/questions/1/answers"
        headers = self._auth("Manager")
        invalid_payloads = [
            {},
            {"answer": " ", "correct": False, "qastate_id": 1},
            {"answer": "Válida", "correct": 0, "qastate_id": 1},
            {"answer": "Válida", "correct": False, "qastate_id": True},
            {"answer": "Válida", "correct": False, "qastate_id": 999},
        ]
        for payload in invalid_payloads:
            with self.subTest(payload=payload):
                response = self.client.post(path, json=payload, headers=headers)
                self.assertEqual(response.status_code, 400)

        missing_question = self.client.post(
            "/api/questions/999/answers",
            json={"answer": "Válida", "correct": False, "qastate_id": 1},
            headers=headers,
        )
        self.assertEqual(missing_question.status_code, 404)

    def test_update_validates_payload_and_missing_answer(self):
        invalid = self.client.patch(
            "/api/answers/1", json={"correct": "true"}, headers=self._auth("Manager")
        )
        self.assertEqual(invalid.status_code, 400)
        empty = self.client.patch("/api/answers/1", json={}, headers=self._auth("Manager"))
        self.assertEqual(empty.status_code, 400)
        missing = self.client.patch(
            "/api/answers/999", json={"correct": True}, headers=self._auth("Manager")
        )
        self.assertEqual(missing.status_code, 404)

    def test_answer_set_is_immutable_after_quiz_has_results(self):
        with self.app.app_context():
            db.session.add(QuizUser(id=1, user_id=1, quiz_id=1, grade=80))
            db.session.commit()

        headers = self._auth("Manager")
        create = self.client.post(
            "/api/questions/1/answers",
            json={"answer": "Nova", "correct": False, "qastate_id": 1},
            headers=headers,
        )
        update = self.client.patch(
            "/api/answers/1", json={"correct": False}, headers=headers
        )
        delete = self.client.delete("/api/answers/1", headers=headers)
        self.assertEqual(create.status_code, 409)
        self.assertEqual(update.status_code, 409)
        self.assertEqual(delete.status_code, 409)

        unchanged = self.client.get("/api/answers/1", headers=headers)
        self.assertTrue(unchanged.get_json()["answer"]["correct"])

    def test_no_participant_quiz_routes_are_registered(self):
        response = self.client.get("/api/quizzes/1/questions")
        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
