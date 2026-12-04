import sys
import unittest
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from flask import Flask
from sqlalchemy.exc import SQLAlchemyError

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from api.public.activities import activities_bp
from api.public.health_areas import health_areas_bp
from api.public.news import news_bp
from db import db
from models import Activity


class FakeQuerySession:
    def __init__(self, rows=(), error=None):
        self.rows = rows
        self.error = error
        self.last_entities = None

    def query(self, *entities):
        self.last_entities = entities
        query = Mock()
        query.join.return_value = query
        query.outerjoin.return_value = query
        query.filter.return_value = query
        query.order_by.return_value = query
        if self.error is not None:
            query.all.side_effect = self.error
        else:
            query.all.return_value = self.rows
        return query


class PublicEndpointsTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI="sqlite://",
        )
        db.init_app(self.app)
        self.app.register_blueprint(health_areas_bp, url_prefix="/api/public")
        self.app.register_blueprint(news_bp, url_prefix="/api/public")
        self.app.register_blueprint(activities_bp, url_prefix="/api/public")
        self.client = self.app.test_client()

    def test_activity_model_has_activity_type_column(self):
        self.assertIn("activity_type", Activity.__table__.columns)
        col = Activity.__table__.columns["activity_type"]
        self.assertTrue(col.nullable)
        self.assertEqual(col.type.length, 50)

    def test_get_public_health_areas_returns_expected_fields(self):
        areas = [
            SimpleNamespace(
                id=1,
                title="Saúde mental",
                subtitle="Cuidar também é falar",
                description="Descrição de saúde mental",
                icon="◌",
            ),
            SimpleNamespace(
                id=2,
                title="Alimentação",
                subtitle=None,
                description="Descrição de alimentação",
                icon=None,
            ),
        ]
        session = FakeQuerySession(rows=areas)

        with self.app.app_context(), patch.object(db, "session", session):
            response = self.client.get("/api/public/health-areas")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json(),
            {
                "items": [
                    {
                        "id": 1,
                        "title": "Saúde mental",
                        "subtitle": "Cuidar também é falar",
                        "description": "Descrição de saúde mental",
                        "icon": "◌",
                    },
                    {
                        "id": 2,
                        "title": "Alimentação",
                        "subtitle": None,
                        "description": "Descrição de alimentação",
                        "icon": None,
                    },
                ]
            },
        )

    def test_get_public_news_returns_expected_fields(self):
        article = SimpleNamespace(
            id=10,
            title="Pausa também é progresso",
            description="Conteúdo da notícia",
            author="Equipa ALFAS",
            news_date=datetime(2026, 11, 18, 10, 0, 0),
            healtharea_id=1,
        )
        session = FakeQuerySession(rows=[(article, "Saúde mental")])

        with self.app.app_context(), patch.object(db, "session", session):
            response = self.client.get("/api/public/news")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json(),
            {
                "items": [
                    {
                        "id": 10,
                        "title": "Pausa também é progresso",
                        "description": "Conteúdo da notícia",
                        "author": "Equipa ALFAS",
                        "news_date": "2026-11-18T10:00:00",
                        "healtharea_id": 1,
                        "healtharea_title": "Saúde mental",
                    }
                ]
            },
        )

    def test_get_public_activities_returns_activity_type_and_expected_fields(self):
        webinar = SimpleNamespace(
            id=1,
            title="Menos stress, mais equilíbrio",
            description="Webinar prático",
            activity_datetime=datetime(2027, 1, 19, 17, 30, 0),
            url="https://alfas.example.pt/webinar-1",
            healtharea_id=1,
            activity_type="Webinar",
        )
        workshop = SimpleNamespace(
            id=2,
            title="À descoberta do prato equilibrado",
            description="Workshop participativo",
            activity_datetime=datetime(2027, 1, 27, 15, 0, 0),
            url=None,
            healtharea_id=2,
            activity_type="Workshop",
        )
        session = FakeQuerySession(
            rows=[(webinar, "Saúde mental"), (workshop, "Alimentação")]
        )

        with self.app.app_context(), patch.object(db, "session", session):
            response = self.client.get("/api/public/activities")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json(),
            {
                "items": [
                    {
                        "id": 1,
                        "title": "Menos stress, mais equilíbrio",
                        "description": "Webinar prático",
                        "activity_datetime": "2027-01-19T17:30:00",
                        "url": "https://alfas.example.pt/webinar-1",
                        "healtharea_id": 1,
                        "healtharea_title": "Saúde mental",
                        "activity_type": "Webinar",
                    },
                    {
                        "id": 2,
                        "title": "À descoberta do prato equilibrado",
                        "description": "Workshop participativo",
                        "activity_datetime": "2027-01-27T15:00:00",
                        "url": None,
                        "healtharea_id": 2,
                        "healtharea_title": "Alimentação",
                        "activity_type": "Workshop",
                    },
                ]
            },
        )

    def test_public_endpoints_handle_database_errors(self):
        session = FakeQuerySession(error=SQLAlchemyError("db unavailable"))

        for path in (
            "/api/public/health-areas",
            "/api/public/news",
            "/api/public/activities",
        ):
            with self.subTest(path=path):
                with (
                    self.app.app_context(),
                    patch.object(db, "session", session),
                    self.assertLogs(self.app.logger, level="ERROR") as logs,
                ):
                    response = self.client.get(path)
                self.assertEqual(response.status_code, 500)
                self.assertIn("error", response.get_json())
                self.assertTrue(logs.output)


if __name__ == "__main__":
    unittest.main()
