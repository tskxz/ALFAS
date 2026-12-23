import sys
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from unittest.mock import patch

from flask import Flask

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from api.auth.parental_consent import (
    parental_consent_bp,
    send_parental_consent_email,
)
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
            JWT_SECRET_KEY="test-jwt-secret-that-is-long-enough-for-tests",
            CONSENT_CODE_SECRET="test-consent-secret-that-is-long-enough",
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
        sent = {}

        def capture_email(consent_request, code):
            sent["code"] = code
            sent["email"] = consent_request.guardian_email
            sent["request_id"] = consent_request.id
            return True

        with patch(
            "api.auth.register.send_parental_consent_email",
            side_effect=capture_email,
        ), patch(
            "api.auth.parental_consent.secrets.randbelow",
            return_value=11111111,
        ):
            response = self.client.post("/api/auth/register", json=payload)
        self.assertEqual(response.status_code, 201)
        return response.get_json()["consent_request"]["id"], sent["code"]

    def _submit_consent(self, request_id, code, decision):
        return self.client.post(
            "/api/parental-consent/respond",
            json={
                "request_id": request_id,
                "code": code,
                "decision": decision,
            },
        )

    def test_registration_sends_code_and_keeps_account_pending(self):
        request_id, code = self._create_minor_request()
        with self.app.app_context():
            user = User.query.filter_by(email="menor@example.pt").first()
            state = db.session.get(Userstate, user.userstate_id)
            consent = db.session.get(ParentalConsentRequest, request_id)
            self.assertEqual(state.state.lower(), "pendente")
            self.assertFalse(user.parental_consent)
            self.assertEqual(consent.status, "pendente")
            self.assertEqual(consent.guardian_email, "encarregado@example.pt")
            self.assertEqual(len(code), 8)
            self.assertNotEqual(consent.code_hash, code)
            self.assertIsNotNone(consent.code_expires_at)

    def test_registration_reports_email_failure_and_returns_resend_reference(self):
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
        with patch(
            "api.auth.register.send_parental_consent_email",
            return_value=False,
        ), patch(
            "api.auth.parental_consent.secrets.randbelow",
            return_value=11111111,
        ):
            response = self.client.post("/api/auth/register", json=payload)

        self.assertEqual(response.status_code, 503)
        request_id = response.get_json()["consent_request_id"]
        with self.app.app_context():
            consent = db.session.get(ParentalConsentRequest, request_id)
            self.assertIsNone(consent.code_sent_at)
            self.assertEqual(consent.status, "pendente")

    def test_acceptance_activates_account(self):
        request_id, code = self._create_minor_request()

        response = self._submit_consent(request_id, code, "granted")
        self.assertEqual(response.status_code, 200)
        with self.app.app_context():
            user = User.query.filter_by(email="menor@example.pt").first()
            state = db.session.get(Userstate, user.userstate_id)
            consent = db.session.get(ParentalConsentRequest, request_id)
            self.assertTrue(user.parental_consent)
            self.assertEqual(state.state.lower(), "ativo")
            self.assertEqual(consent.status, "concedido")

    def test_refusal_does_not_activate_account(self):
        request_id, code = self._create_minor_request()

        response = self._submit_consent(request_id, code, "refused")
        self.assertEqual(response.status_code, 200)
        with self.app.app_context():
            user = User.query.filter_by(email="menor@example.pt").first()
            state = db.session.get(Userstate, user.userstate_id)
            consent = db.session.get(ParentalConsentRequest, request_id)
            self.assertFalse(user.parental_consent)
            self.assertEqual(state.state.lower(), "recusado")
            self.assertEqual(consent.status, "recusado")

    def test_refusal_email_link_requires_confirmation_and_cancels(self):
        request_id, _ = self._create_minor_request()
        with self.app.app_context():
            consent = db.session.get(ParentalConsentRequest, request_id)
            with patch(
                "api.auth.parental_consent._smtp_send",
                return_value=True,
            ) as smtp_send:
                with patch(
                    "api.auth.parental_consent.render_template",
                    return_value="<html>consent email</html>",
                ) as render_template:
                    with self.app.test_request_context(
                        "/api/auth/register",
                        base_url="http://127.0.0.1:5000",
                    ):
                        self.assertTrue(
                            send_parental_consent_email(consent, "12345678")
                        )
            email_body = smtp_send.call_args.args[2]
            self.assertEqual(
                smtp_send.call_args.kwargs["html_body"],
                "<html>consent email</html>",
            )
            self.assertEqual(
                render_template.call_args.args[0],
                "emails/parental_consent.html",
            )
            self.assertEqual(render_template.call_args.kwargs["code"], "12345678")

        link = next(line for line in email_body.splitlines() if "/refuse?" in line)
        parsed = urlparse(link)
        query = parse_qs(parsed.query)
        refusal_url = f"{parsed.path}?{parsed.query}"

        confirmation = self.client.get(refusal_url)
        self.assertEqual(confirmation.status_code, 200)
        self.assertIn("Sim, cancelar o registo", confirmation.get_data(as_text=True))
        with self.app.app_context():
            consent = db.session.get(ParentalConsentRequest, request_id)
            self.assertEqual(consent.status, "pendente")

        cancelled = self.client.post(
            refusal_url,
            data={
                "expires": query["expires"][0],
                "signature": query["signature"][0],
            },
        )
        self.assertEqual(cancelled.status_code, 200)
        with self.app.app_context():
            consent = db.session.get(ParentalConsentRequest, request_id)
            user = db.session.get(User, consent.user_id)
            state = db.session.get(Userstate, user.userstate_id)
            self.assertEqual(consent.status, "recusado")
            self.assertFalse(user.parental_consent)
            self.assertEqual(state.state.lower(), "recusado")

    def test_code_can_only_be_used_once(self):
        request_id, code = self._create_minor_request()
        self.assertEqual(self._submit_consent(request_id, code, "granted").status_code, 200)
        self.assertEqual(self._submit_consent(request_id, code, "refused").status_code, 409)

    def test_five_wrong_codes_require_resend(self):
        request_id, code = self._create_minor_request()
        for attempt in range(4):
            response = self._submit_consent(request_id, "00000000", "granted")
            self.assertEqual(response.status_code, 400, f"attempt {attempt + 1}")

        response = self._submit_consent(request_id, "00000000", "granted")
        self.assertEqual(response.status_code, 429)
        self.assertEqual(self._submit_consent(request_id, code, "granted").status_code, 429)

    def test_expired_code_can_be_resent_and_old_code_stops_working(self):
        request_id, old_code = self._create_minor_request()
        sent = {}

        def capture_email(consent_request, code):
            sent["code"] = code
            return True

        with patch(
            "api.auth.parental_consent.send_parental_consent_email",
            side_effect=capture_email,
        ), patch("api.auth.parental_consent.secrets.randbelow", return_value=12345678):
            cooldown_response = self.client.post(
                f"/api/parental-consent/{request_id}/resend"
            )
        self.assertEqual(cooldown_response.status_code, 429)

        with self.app.app_context():
            consent = db.session.get(ParentalConsentRequest, request_id)
            consent.code_sent_at = datetime.utcnow() - timedelta(minutes=10)
            consent.code_expires_at = datetime.utcnow() - timedelta(minutes=1)
            db.session.commit()

        self.assertEqual(
            self._submit_consent(request_id, old_code, "granted").status_code,
            410,
        )
        with patch(
            "api.auth.parental_consent.send_parental_consent_email",
            side_effect=capture_email,
        ), patch("api.auth.parental_consent.secrets.randbelow", return_value=12345678):
            resend = self.client.post(
                f"/api/parental-consent/{request_id}/resend"
            )

        self.assertEqual(resend.status_code, 200)
        self.assertEqual(sent["code"], "12345678")
        self.assertEqual(self._submit_consent(request_id, old_code, "granted").status_code, 400)
        self.assertEqual(
            self._submit_consent(request_id, sent["code"], "granted").status_code,
            200,
        )

    def test_expired_request_stays_inactive(self):
        request_id, code = self._create_minor_request()
        with self.app.app_context():
            consent = db.session.get(ParentalConsentRequest, request_id)
            consent.expires_at = datetime.utcnow() - timedelta(minutes=1)
            db.session.commit()

        response = self._submit_consent(request_id, code, "granted")
        self.assertEqual(response.status_code, 410)
        with self.app.app_context():
            user = User.query.filter_by(email="menor@example.pt").first()
            state = db.session.get(Userstate, user.userstate_id)
            consent = db.session.get(ParentalConsentRequest, request_id)
            self.assertFalse(user.parental_consent)
            self.assertEqual(state.state.lower(), "pendente")
            self.assertEqual(consent.status, "expirado")


if __name__ == "__main__":
    unittest.main()
