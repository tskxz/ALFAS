import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from flask import Flask
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from api.metrics import metrics_bp
from db import db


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
