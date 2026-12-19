import hashlib
import os
import smtplib
from datetime import datetime
from email.message import EmailMessage

from apscheduler.schedulers.background import BackgroundScheduler
from flask import Blueprint, current_app, jsonify, request
from sqlalchemy.exc import SQLAlchemyError

from db import db
from models import ParentalConsentRequest, User, Userstate


parental_consent_bp = Blueprint("parental_consent", __name__)
CONSENT_CLEANUP_SCHEDULER_KEY = "parental_consent_cleanup_scheduler"
CONSENT_CLEANUP_INTERVAL_SECONDS = 60


def _smtp_send(recipient, subject, body):
    host = os.environ.get("SMTP_HOST")
    if not host:
        current_app.logger.warning("SMTP_HOST não está configurado; email não enviado.")
        return False

    message = EmailMessage()
    message["To"] = recipient
    message["From"] = os.environ.get("SMTP_FROM", "noreply@alfas.local")
    message["Subject"] = subject
    message.set_content(body)

    try:
        port = int(os.environ.get("SMTP_PORT", "587"))
        with smtplib.SMTP(host, port, timeout=10) as smtp:
            smtp.ehlo()
            if os.environ.get("SMTP_USE_TLS", "true").lower() == "true":
                smtp.starttls()
                smtp.ehlo()
            username = os.environ.get("SMTP_USER")
            password = os.environ.get("SMTP_PASSWORD")
            if username:
                smtp.login(username, password or "")
            smtp.send_message(message)
        return True
    except (smtplib.SMTPException, OSError, ValueError):
        current_app.logger.exception("Erro ao enviar email de consentimento parental.")
        return False


def send_parental_consent_email(consent_request, token):
    base_url = os.environ.get("CONSENT_RESPONSE_BASE_URL", "http://localhost:5000").rstrip("/")
    accept_url = f"{base_url}/api/parental-consent/{token}/accept"
    refuse_url = f"{base_url}/api/parental-consent/{token}/refuse"
    body = (
        f"Foi solicitado o consentimento parental para o registo de {consent_request.guardian_name}.\n\n"
        f"Autorizar: {accept_url}\n"
        f"Recusar: {refuse_url}\n"
    )
    return _smtp_send(
        consent_request.guardian_email,
        "Pedido de consentimento parental - ALFAS",
        body,
    )


def _token_hash(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def expire_pending_consent_requests(app):
    with app.app_context():
        now = datetime.utcnow()
        try:
            requests = ParentalConsentRequest.query.filter(
                ParentalConsentRequest.status == "pendente",
                ParentalConsentRequest.expires_at <= now,
            ).all()
            for consent_request in requests:
                consent_request.status = "expirado"
                consent_request.responded_at = now
                user = db.session.get(User, consent_request.user_id)
                if user:
                    pending = Userstate.query.filter(
                        db.func.lower(Userstate.state) == "pendente"
                    ).first()
                    if pending:
                        user.userstate_id = pending.id
                    _smtp_send(
                        consent_request.guardian_email,
                        "Pedido de consentimento parental expirado - ALFAS",
                        f"O pedido de consentimento para {user.name} expirou.",
                    )
                    if user.email:
                        _smtp_send(
                            user.email,
                            "Pedido de consentimento parental expirado - ALFAS",
                            "O pedido de consentimento parental expirou. O registo permanece pendente.",
                        )
            db.session.commit()
            return len(requests)
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Erro ao expirar pedidos de consentimento parental.")
            raise


def start_consent_cleanup_scheduler(app, interval_seconds=CONSENT_CLEANUP_INTERVAL_SECONDS):
    existing_scheduler = app.extensions.get(CONSENT_CLEANUP_SCHEDULER_KEY)
    if existing_scheduler:
        return existing_scheduler

    scheduler = BackgroundScheduler(timezone="UTC", daemon=True)
    scheduler.add_job(
        expire_pending_consent_requests,
        trigger="interval",
        seconds=interval_seconds,
        id="expire_parental_consent_requests",
        args=[app],
        max_instances=1,
        coalesce=True,
    )
    scheduler.start()
    app.extensions[CONSENT_CLEANUP_SCHEDULER_KEY] = scheduler
    return scheduler


def _respond(token, decision):
    expire_pending_consent_requests(current_app._get_current_object())
    consent_request = ParentalConsentRequest.query.filter_by(
        token_hash=_token_hash(token)
    ).first()
    if not consent_request:
        return jsonify({"error": "Pedido de consentimento inválido."}), 404
    if consent_request.status == "expirado":
        return jsonify({"error": "O pedido de consentimento expirou."}), 410
    if consent_request.status != "pendente":
        return jsonify({"error": "O pedido de consentimento já foi respondido."}), 409

    try:
        user = db.session.get(User, consent_request.user_id)
        if not user:
            return jsonify({"error": "Pedido de consentimento inválido."}), 404

        if decision == "granted":
            consent_request.status = "concedido"
            consent_request.responded_at = datetime.utcnow()
            user.parental_consent = True
            target_state = "ativo"
        else:
            consent_request.status = "recusado"
            consent_request.responded_at = datetime.utcnow()
            user.parental_consent = False
            target_state = "recusado"

        user_state = Userstate.query.filter(
            db.func.lower(Userstate.state) == target_state
        ).first()
        if not user_state:
            user_state = Userstate(state=target_state.capitalize())
            db.session.add(user_state)
            db.session.flush()
        user.userstate_id = user_state.id
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Erro ao guardar resposta de consentimento parental.")
        return jsonify({"error": "Não foi possível guardar a resposta."}), 500

    return jsonify({"status": consent_request.status}), 200


@parental_consent_bp.post("/parental-consent/<token>/respond")
def respond_consent(token):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Indique a resposta de consentimento."}), 400
    decision_value = data.get("decision")
    if not isinstance(decision_value, str):
        return jsonify({"error": "Indique a resposta de consentimento."}), 400

    normalized = decision_value.strip().lower()
    if normalized in ("granted", "accepted", "accept", "concedido", "aceite", "true"):
        decision = "granted"
    elif normalized in ("refused", "denied", "refuse", "recusado", "negado", "false"):
        decision = "refused"
    else:
        return jsonify({"error": "Resposta de consentimento inválida."}), 400

    return _respond(token, decision)


@parental_consent_bp.route(
    "/parental-consent/<token>/<decision>",
    methods=["GET", "POST"],
)
def respond_consent_from_email(token, decision):
    if decision == "accept":
        normalized = "granted"
    elif decision == "refuse":
        normalized = "refused"
    else:
        return jsonify({"error": "Resposta de consentimento inválida."}), 400
    return _respond(token, normalized)
