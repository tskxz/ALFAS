import sys
import unittest
from pathlib import Path

from flask import Flask
from sqlalchemy import event

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from api.genders.get_genders import genders_bp
from api.schoolyears.get_schoolyears import schoolyears_bp
from db import db
from models import Gender, Schoolyear
from seeders.base_seeder import seed_base_data


def _assign_sqlite_id(mapper, connection, target):
    if getattr(target, "id", None) is None:
        table = mapper.local_table
        max_id = connection.execute(
            db.select(db.func.coalesce(db.func.max(table.c.id), 0))
        ).scalar()
        target.id = max_id + 1


class GendersAndSchoolyearsTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI="sqlite://",
        )
        db.init_app(self.app)
        self.app.register_blueprint(genders_bp, url_prefix="/api")
        self.app.register_blueprint(schoolyears_bp, url_prefix="/api")
        self.client = self.app.test_client()

        for model in (Gender, Schoolyear):
            event.listen(model, "before_insert", _assign_sqlite_id)

        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        for model in (Gender, Schoolyear):
            event.remove(model, "before_insert", _assign_sqlite_id)

    def test_get_genders_returns_seeded_data_and_does_not_insert(self):
        # Com a tabela vazia, GET não deve inserir registos
        empty_res = self.client.get("/api/genders")
        self.assertEqual(empty_res.status_code, 200)
        self.assertEqual(empty_res.get_json(), [])

        with self.app.app_context():
            seed_base_data()
            db.session.commit()

        res = self.client.get("/api/genders")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(len(data), 3)
        self.assertEqual([item["gender"] for item in data], ["Feminino", "Masculino", "Outro"])

    def test_get_schoolyears_returns_seeded_data_and_does_not_insert(self):
        # Com a tabela vazia, GET não deve inserir registos
        empty_res = self.client.get("/api/schoolyears")
        self.assertEqual(empty_res.status_code, 200)
        self.assertEqual(empty_res.get_json(), [])

        with self.app.app_context():
            seed_base_data()
            db.session.commit()

        res = self.client.get("/api/schoolyears")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(len(data), 15)
        self.assertEqual(data[0]["schoolyear"], "1.º ano")
        self.assertEqual(data[-1]["schoolyear"], "CTeSP")


if __name__ == "__main__":
    unittest.main()