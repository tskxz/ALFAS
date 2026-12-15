import sys
import unittest
from pathlib import Path

from flask import Flask
from sqlalchemy import event

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from api.public.activities import activities_bp
from api.public.news import news_bp
from db import db
from models import Activity, News
from seeders.activities_seeder import seed_activities
from seeders.base_seeder import seed_base_data
from seeders.news_seeder import seed_news


def _assign_sqlite_id(mapper, connection, target):
    if getattr(target, "id", None) is None:
        table = mapper.local_table
        max_id = connection.execute(
            db.select(db.func.coalesce(db.func.max(table.c.id), 0))
        ).scalar()
        target.id = max_id + 1


class PublicSeedersTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI="sqlite://",
        )
        db.init_app(self.app)
        self.app.register_blueprint(activities_bp, url_prefix="/api/public")
        self.app.register_blueprint(news_bp, url_prefix="/api/public")
        self.client = self.app.test_client()

        for model in (Activity, News):
            event.listen(model, "before_insert", _assign_sqlite_id)

        with self.app.app_context():
            db.create_all()
            seed_base_data()
            db.session.commit()
            seed_activities()
            seed_news()
            db.session.commit()

    def tearDown(self):
        for model in (Activity, News):
            event.remove(model, "before_insert", _assign_sqlite_id)

    def test_seeded_activities_are_returned_by_public_endpoint(self):
        res = self.client.get("/api/public/activities")
        self.assertEqual(res.status_code, 200)
        items = res.get_json()["items"]
        self.assertGreaterEqual(len(items), 4)
        self.assertTrue(all(item["healtharea_title"] for item in items))

    def test_seeded_news_are_returned_by_public_endpoint(self):
        res = self.client.get("/api/public/news")
        self.assertEqual(res.status_code, 200)
        items = res.get_json()["items"]
        self.assertGreaterEqual(len(items), 4)
        self.assertTrue(all(item["healtharea_title"] for item in items))


if __name__ == "__main__":
    unittest.main()