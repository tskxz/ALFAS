import sys
import unittest
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

from flask import Flask

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from api.auth.parental_consent import parental_consent_bp
from api.auth.register import register_bp
from db import db
from models import (
    Gender,
    ParentalConsentRequest,
    Role,
    RoleUser,
    Schoolyear,
    User,
    Userstate,
)


class ParentalConsentEndpointTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI="sqlite://",
        )
        db.init_app(self.app)
        self.app.register_blueprint(register_bp, url_prefix="/api")
        self.app.register_blueprint(parental_consent_bp, url_prefix="/api")
        self.tables = [
            Gender.__table__,
            Schoolyear.__table__,
            Userstate.__table__,
            Role.__table__,
            RoleUser.__table__,
            User.__table__,
            ParentalConsentRequest.__table__,
        ]
        with self.app.app_context():
            db.metadata.create_all(bind=db.engine, tables=self.tables)
        self.client = self.app.test_client()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.metadata.drop_all(bind=db.engine, tables=self.tables)
            db.engine.dispose()

    def _create_minor_request(self):
        payload = {
            "name": "Menor Teste",
            "email": "menor@example.pt",
            "birth_date": "2012-01-01",
            "schoolyear": "10.º ano",
            "gender": "Feminino",
            "password": "Password1",
            "guardian_name": "Encarregado Teste",
            "guardian_email": "encarregado@example.pt",
        }
        with patch("api.auth.register.send_parental_consent_email", return_value=True):
            response = self.client.post("/api/auth/register", json=payload)
        self.assertEqual(response.status_code, 201)
        with self.app.app_context():
            user = User.query.filter_by(email="menor@example.pt").first()
            consent = ParentalConsentRequest.query.filter_by(user_id=user.id).first()
            token_hash = consent.token_hash
        return user.id, token_hash

    def test_minor_registration_creates_pending_consent_request(self):
        _, token_hash = self._create_minor_request()
        with self.app.app_context():
            user = User.query.filter_by(email="menor@example.pt").first()
            state = db.session.get(Userstate, user.userstate_id)
            consent = ParentalConsentRequest.query.filter_by(token_hash=token_hash).first()
            self.assertEqual(state.state.lower(), "pendente")
            self.assertFalse(user.parental_consent)
            self.assertEqual(consent.status, "pendente")
            self.assertEqual(consent.guardian_email, "encarregado@example.pt")

    def test_acceptance_activates_account(self):
        _, token_hash = self._create_minor_request()
        token = "known-token"
        with self.app.app_context():
            consent = ParentalConsentRequest.query.filter_by(token_hash=token_hash).first()
            consent.token_hash = sha256(token.encode("utf-8")).hexdigest()
            db.session.commit()

        response = self.client.post(
            "/api/parental-consent/known-token/respond",
            json={"decision": "granted"},
        )
        self.assertEqual(response.status_code, 200)
        with self.app.app_context():
            user = User.query.filter_by(email="menor@example.pt").first()
            state = db.session.get(Userstate, user.userstate_id)
            consent = ParentalConsentRequest.query.filter_by(user_id=user.id).first()
            self.assertTrue(user.parental_consent)
            self.assertEqual(state.state.lower(), "ativo")
            self.assertEqual(consent.status, "concedido")

    def test_refusal_does_not_activate_account(self):
        _, token_hash = self._create_minor_request()
        token = "refusal-token"
        with self.app.app_context():
            consent = ParentalConsentRequest.query.filter_by(token_hash=token_hash).first()
            consent.token_hash = sha256(token.encode("utf-8")).hexdigest()
            db.session.commit()

        response = self.client.post(
            "/api/parental-consent/refusal-token/respond",
            json={"decision": "refused"},
        )
        self.assertEqual(response.status_code, 200)
        with self.app.app_context():
            user = User.query.filter_by(email="menor@example.pt").first()
            state = db.session.get(Userstate, user.userstate_id)
            consent = ParentalConsentRequest.query.filter_by(user_id=user.id).first()
            self.assertFalse(user.parental_consent)
            self.assertEqual(state.state.lower(), "recusado")
            self.assertEqual(consent.status, "recusado")

    def test_expired_request_keeps_account_pending(self):
        _, token_hash = self._create_minor_request()
        token = "expired-token"
        with self.app.app_context():
            consent = ParentalConsentRequest.query.filter_by(token_hash=token_hash).first()
            consent.token_hash = sha256(token.encode("utf-8")).hexdigest()
            consent.expires_at = datetime.utcnow() - timedelta(minutes=1)
            db.session.commit()

        response = self.client.get("/api/parental-consent/expired-token/accept")
        self.assertEqual(response.status_code, 410)
        with self.app.app_context():
            user = User.query.filter_by(email="menor@example.pt").first()
            state = db.session.get(Userstate, user.userstate_id)
            consent = ParentalConsentRequest.query.filter_by(user_id=user.id).first()
            self.assertFalse(user.parental_consent)
            self.assertEqual(state.state.lower(), "pendente")
            self.assertEqual(consent.status, "expirado")


if __name__ == "__main__":
    unittest.main()
