import sys
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import Mock, patch

from flask import Flask
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from api.auth.tokens import create_access_token
from api.metrics import metrics_bp
from db import db
from models import RevokedToken, User, Userstate


class UserMetricsTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI="sqlite://",
            JWT_SECRET_KEY="test-jwt-secret-that-is-at-least-32-bytes",
        )
        db.init_app(self.app)
        self.app.register_blueprint(metrics_bp, url_prefix="/api/metrics")
        self.client = self.app.test_client()

        with self.app.app_context():
            db.metadata.create_all(
                bind=db.engine,
                tables=[Userstate.__table__, User.__table__, RevokedToken.__table__],
            )
            active = Userstate(state="Ativo")
            pending = Userstate(state="Pendente")
            padded_active = Userstate(state="  ATIVO  ")
            db.session.add_all([active, pending, padded_active])
            db.session.flush()
            db.session.add_all(
                [
                    self._user(1, "active@example.pt", active.id),
                    self._user(2, "pending@example.pt", pending.id),
                    self._user(3, "another-active@example.pt", padded_active.id),
                ]
            )
            db.session.commit()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.engine.dispose()

    @staticmethod
    def _user(user_id, email, userstate_id):
        return User(
            id=user_id,
            name="Utilizador",
            gender_id=1,
            schoolyear_id=1,
            birth_date=date(2000, 1, 1),
            email=email,
            password="hashed-password",
            userstate_id=userstate_id,
        )

    def _authorization(self, *roles):
        with self.app.app_context():
            token = create_access_token(1, roles)
        return {"Authorization": f"Bearer {token}"}

    def test_users_count_returns_total_and_active_users_for_management_roles(self):
        for role in ("Manager", "Admin"):
            with self.subTest(role=role):
                response = self.client.get(
                    "/api/metrics/users-count",
                    headers=self._authorization(role),
                )

                self.assertEqual(response.status_code, 200)
                self.assertEqual(
                    response.get_json(),
                    {"total_users": 3, "active_users": 2},
                )

    def test_users_count_requires_authentication_and_management_role(self):
        response = self.client.get("/api/metrics/users-count")
        self.assertEqual(response.status_code, 401)

        response = self.client.get(
            "/api/metrics/users-count",
            headers=self._authorization("Registado"),
        )
        self.assertEqual(response.status_code, 403)


class ResourceMetricsEndpointTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI="sqlite://",
        )
        db.init_app(self.app)
        self.app.register_blueprint(metrics_bp, url_prefix="/api/metrics")
        self.client = self.app.test_client()

    def test_resources_overview_returns_aggregated_counts(self):
        engine = create_engine("sqlite://")
        with engine.begin() as connection:
            connection.exec_driver_sql(
                "CREATE TABLE resourcestates (id INTEGER PRIMARY KEY, state VARCHAR(50))"
            )
            connection.exec_driver_sql(
                "CREATE TABLE resources (id INTEGER PRIMARY KEY, resourcestate_id INTEGER)"
            )
            connection.exec_driver_sql(
                "CREATE TABLE resource_user (id INTEGER PRIMARY KEY)"
            )
            connection.exec_driver_sql(
                "INSERT INTO resourcestates (id, state) VALUES "
                "(1, 'publicado'), (2, 'rascunho'), (3, ' Publicado ')"
            )
            connection.exec_driver_sql(
                "INSERT INTO resources (id, resourcestate_id) VALUES "
                "(1, 1), (2, 2), (3, 3)"
            )
            connection.exec_driver_sql(
                "INSERT INTO resource_user (id) VALUES (1), (2), (3)"
            )

            with self.app.app_context(), patch.object(db, "session", connection):
                response = self.client.get("/api/metrics/resources-overview")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json(),
            {"published_resources": 2, "registrations": 3},
        )
        engine.dispose()

    def test_resources_overview_reports_database_errors(self):
        session = Mock()
        session.execute.side_effect = SQLAlchemyError("db unavailable")

        with (
            self.app.app_context(),
            patch.object(db, "session", session),
            self.assertLogs(self.app.logger, level="ERROR"),
        ):
            response = self.client.get("/api/metrics/resources-overview")

        self.assertEqual(response.status_code, 500)
        self.assertEqual(
            response.get_json(),
            {"error": "Não foi possível carregar as métricas de recursos."},
        )


if __name__ == "__main__":
    unittest.main()
