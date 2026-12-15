import sys
import unittest
from pathlib import Path

from flask import Flask
from sqlalchemy import event

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from api.auth.login import auth_bp
from db import db
from models import Role, RoleUser, User
from seeders.base_seeder import seed_base_data
from seeders.users_seeder import seed_users


def _assign_sqlite_id(mapper, connection, target):
    if getattr(target, "id", None) is None:
        table = mapper.local_table
        max_id = connection.execute(
            db.select(db.func.coalesce(db.func.max(table.c.id), 0))
        ).scalar()
        target.id = max_id + 1


class SeederRoleAuthorizationTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI="sqlite://",
            JWT_SECRET_KEY="test-jwt-secret-that-is-at-least-32-bytes",
        )
        db.init_app(self.app)
        self.app.register_blueprint(auth_bp, url_prefix="/api/auth")
        self.client = self.app.test_client()

        event.listen(User, "before_insert", _assign_sqlite_id)

        with self.app.app_context():
            db.create_all()
            seed_base_data()
            db.session.commit()
            seed_users()
            db.session.commit()

    def tearDown(self):
        event.remove(User, "before_insert", _assign_sqlite_id)

    def test_base_seeder_creates_manager_role(self):
        with self.app.app_context():
            manager_role = Role.query.filter_by(name="Manager").first()
            legacy_role = Role.query.filter_by(name="Content Manager").first()

        self.assertIsNotNone(manager_role)
        self.assertIsNone(legacy_role)

    def test_seeded_manager_user_can_access_manager_protected_route(self):
        with self.app.app_context():
            gestor = User.query.filter_by(email="gestor@alfas.test").first()
            self.assertIsNotNone(gestor)
            role_names = [
                role.name
                for role in db.session.query(Role)
                .join(RoleUser, RoleUser.role_id == Role.id)
                .filter(RoleUser.user_id == gestor.id)
                .all()
            ]
            self.assertEqual(role_names, ["Manager"])

        login_res = self.client.post(
            "/api/auth/login",
            json={"email": "gestor@alfas.test", "password": "Gestor123!"},
        )
        self.assertEqual(login_res.status_code, 200)
        login_data = login_res.get_json()
        self.assertEqual(login_data["user"]["role"], "Manager")

        protected_res = self.client.get(
            "/api/auth/role-test",
            headers={"Authorization": f"Bearer {login_data['access_token']}"},
        )
        self.assertEqual(protected_res.status_code, 200)
        self.assertEqual(protected_res.get_json()["role"], "Manager")


if __name__ == "__main__":
    unittest.main()