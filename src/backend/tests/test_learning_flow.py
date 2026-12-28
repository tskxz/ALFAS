import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from api.auth.tokens import create_access_token
from api.public.resources import public_resources_bp
from api.resources import learning_bp
from db import db
from models import (
    Answer,
    Gender,
    Healtharea,
    Qastate,
    Question,
    Quiz,
    QuizUser,
    QuizUserAnswer,
    Quiztype,
    Resource,
    Resourcelevel,
    ResourcelevelUser,
    Resourcestate,
    Resourcetype,
    ResourceUser,
    Schoolyear,
    User,
    Userstate,
)


class LearningFlowTests(unittest.TestCase):
    def setUp(self):
        from flask import Flask

        self.app = Flask(__name__)
        self.app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI="sqlite://",
            JWT_SECRET_KEY="test-jwt-secret-that-is-at-least-32-bytes",
        )
        db.init_app(self.app)
        self.app.register_blueprint(learning_bp, url_prefix="/api")
        self.app.register_blueprint(public_resources_bp, url_prefix="/api/public")
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()
            db.session.add_all(
                [
                    Gender(id=1, gender="Outro"),
                    Schoolyear(id=1, schoolyear="10.º ano"),
                    Userstate(id=1, state="Ativo"),
                    Resourcestate(id=1, state="Publicado"),
                    Resourcetype(id=1, type="Curso"),
                    Healtharea(
                        id=1,
                        title="Saúde Mental",
                        resourcestate_id=1,
                    ),
                    Qastate(id=1, state="Publicado"),
                    Quiztype(id=1, type="Diagnóstico"),
                    Quiztype(id=2, type="Final"),
                    User(
                        id=1,
                        name="Utilizador",
                        gender_id=1,
                        schoolyear_id=1,
                        birth_date=date(2000, 1, 1),
                        email="user@example.pt",
                        password="hashed-password",
                        userstate_id=1,
                    ),
                    Resource(
                        id=10,
                        name="Gerir a Ansiedade",
                        description="Curso de exemplo",
                        healtharea_id=1,
                        resourcetype_id=1,
                        resourcestate_id=1,
                    ),
                    Quiz(
                        id=1,
                        name="Diagnóstico",
                        resource_id=10,
                        quiztype_id=1,
                        qastate_id=1,
                    ),
                    Quiz(
                        id=2,
                        name="Final",
                        resource_id=10,
                        quiztype_id=2,
                        qastate_id=1,
                    ),
                    Resourcelevel(
                        id=1,
                        level=1,
                        title="Primeiro nível",
                        description="Conteúdo inicial",
                        resource_id=10,
                        resourcestate_id=1,
                    ),
                    Resourcelevel(
                        id=2,
                        level=2,
                        title="Segundo nível",
                        description="Conteúdo seguinte",
                        resource_id=10,
                        resourcestate_id=1,
                    ),
                    Question(id=1, title="Pergunta de diagnóstico", quiz_id=1, qastate_id=1),
                    Question(id=2, title="Pergunta final", quiz_id=2, qastate_id=1),
                    Answer(
                        id=11,
                        answer="Opção certa",
                        question_id=1,
                        correct=True,
                        qastate_id=1,
                    ),
                    Answer(
                        id=12,
                        answer="Opção errada",
                        question_id=1,
                        correct=False,
                        qastate_id=1,
                    ),
                    Answer(
                        id=21,
                        answer="Opção errada",
                        question_id=2,
                        correct=False,
                        qastate_id=1,
                    ),
                    Answer(
                        id=22,
                        answer="Opção certa",
                        question_id=2,
                        correct=True,
                        qastate_id=1,
                    ),
                ]
            )
            db.session.commit()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.engine.dispose()

    def _headers(self):
        with self.app.app_context():
            token = create_access_token(1, ["Registado"])
        return {"Authorization": f"Bearer {token}"}

    def _submit_diagnostic(self):
        return self.client.post(
            "/api/resources/10/quizzes/diagnostic",
            headers=self._headers(),
            json={"answers": [{"question_id": 1, "answer_id": 11}]},
        )

    def test_resource_catalog_contains_published_resources(self):
        response = self.client.get("/api/public/resources")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["items"][0]["name"], "Gerir a Ansiedade")

    def test_content_and_final_are_blocked_until_diagnostic_and_completion(self):
        headers = self._headers()
        progress = self.client.get(
            "/api/resources/10/learning",
            headers=headers,
        )
        self.assertEqual(
            progress.get_json()["status"],
            {"diagnostic": "available", "content": "blocked", "final": "blocked"},
        )
        self.assertEqual(progress.get_json()["levels"], [])
        self.assertEqual(
            self.client.get(
                "/api/resources/10/quizzes/final",
                headers=headers,
            ).status_code,
            403,
        )

        self.assertEqual(self._submit_diagnostic().status_code, 201)
        progress = self.client.get("/api/resources/10/learning", headers=headers)
        self.assertEqual(progress.get_json()["status"]["content"], "available")
        self.assertEqual(
            [level["status"] for level in progress.get_json()["levels"]],
            ["available", "blocked"],
        )
        self.assertEqual(
            self.client.post(
                "/api/resources/10/levels/2/complete",
                headers=headers,
            ).status_code,
            409,
        )

        self.client.post("/api/resources/10/levels/1/complete", headers=headers)
        self.assertEqual(
            self.client.get(
                "/api/resources/10/quizzes/final",
                headers=headers,
            ).status_code,
            403,
        )
        self.client.post("/api/resources/10/levels/2/complete", headers=headers)

        progress = self.client.get("/api/resources/10/learning", headers=headers)
        self.assertEqual(
            progress.get_json()["status"],
            {"diagnostic": "completed", "content": "completed", "final": "available"},
        )
        final_quiz = self.client.get("/api/resources/10/quizzes/final", headers=headers)
        self.assertEqual(final_quiz.status_code, 200)
        self.assertNotIn("correct", final_quiz.get_json()["quiz"]["questions"][0]["answers"][0])

    def test_quiz_answers_and_level_progress_are_persisted(self):
        self.assertEqual(self._submit_diagnostic().status_code, 201)
        with self.app.app_context():
            attempt = QuizUser.query.filter_by(user_id=1, quiz_id=1).one()
            saved_answer = QuizUserAnswer.query.filter_by(
                quiz_user_id=attempt.id,
                question_id=1,
            ).one()
            progress = ResourcelevelUser.query.filter_by(
                user_id=1,
                resourcelevel_id=1,
            ).first()
            self.assertEqual(float(attempt.grade), 100.0)
            self.assertEqual(saved_answer.answer_id, 11)
            self.assertIsNone(progress)

        self.client.post(
            "/api/resources/10/levels/1/complete",
            headers=self._headers(),
        )
        with self.app.app_context():
            progress = ResourcelevelUser.query.filter_by(
                user_id=1,
                resourcelevel_id=1,
            ).one()
            resource_progress = ResourceUser.query.filter_by(
                user_id=1,
                resource_id=10,
            ).one()
            self.assertEqual(float(progress.progress), 100.0)
            self.assertFalse(resource_progress.completed)

    def test_incomplete_or_foreign_answers_are_rejected(self):
        headers = self._headers()
        incomplete = self.client.post(
            "/api/resources/10/quizzes/diagnostic",
            headers=headers,
            json={"answers": []},
        )
        self.assertEqual(incomplete.status_code, 400)

        foreign_answer = self.client.post(
            "/api/resources/10/quizzes/diagnostic",
            headers=headers,
            json={"answers": [{"question_id": 1, "answer_id": 22}]},
        )
        self.assertEqual(foreign_answer.status_code, 400)
        with self.app.app_context():
            self.assertEqual(QuizUser.query.count(), 0)

    def test_final_answers_are_saved_after_all_levels_are_complete(self):
        self._submit_diagnostic()
        headers = self._headers()
        self.client.post("/api/resources/10/levels/1/complete", headers=headers)
        self.client.post("/api/resources/10/levels/2/complete", headers=headers)
        result = self.client.post(
            "/api/resources/10/quizzes/final",
            headers=headers,
            json={"answers": [{"question_id": 2, "answer_id": 22}]},
        )
        self.assertEqual(result.status_code, 201)
        self.assertEqual(result.get_json()["result"]["grade"], 100.0)

        with self.app.app_context():
            attempt = QuizUser.query.filter_by(user_id=1, quiz_id=2).one()
            self.assertEqual(
                QuizUserAnswer.query.filter_by(quiz_user_id=attempt.id).count(),
                1,
            )
            resource_progress = ResourceUser.query.filter_by(
                user_id=1,
                resource_id=10,
            ).one()
            self.assertTrue(resource_progress.completed)
            self.assertIsNotNone(resource_progress.completed_at)

        status = self.client.get("/api/resources/10/learning", headers=headers)
        self.assertEqual(status.get_json()["status"]["final"], "completed")


if __name__ == "__main__":
    unittest.main()
