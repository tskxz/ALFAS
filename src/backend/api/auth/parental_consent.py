import hashlib
import html
import hmac
import os
import re
import secrets
import smtplib
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage

from apscheduler.schedulers.background import BackgroundScheduler
from flask import (
    Blueprint,
    Response,
    current_app,
    jsonify,
    render_template,
    request,
    url_for,
)
from sqlalchemy.exc import SQLAlchemyError

from db import db
from models import ParentalConsentRequest, User, Userstate


parental_consent_bp = Blueprint(
    "parental_consent",
    __name__,
    template_folder="../../templates",
)
CONSENT_CLEANUP_SCHEDULER_KEY = "parental_consent_cleanup_scheduler"
CONSENT_CLEANUP_INTERVAL_SECONDS = 60
CONSENT_CODE_LENGTH = 8
CONSENT_CODE_MAX_ATTEMPTS = 5


def _positive_setting(name, default):
    value = os.environ.get(name)
    if value is None:
        return default
    try:
        parsed = int(value)
    except ValueError as exc:
        raise RuntimeError(f"{name} tem de ser um número inteiro positivo.") from exc
    if parsed <= 0:
        raise RuntimeError(f"{name} tem de ser um número inteiro positivo.")
    return parsed


def _code_hash(user_id, code):
    secret = _consent_secret()
    value = f"{user_id}:{code}".encode("utf-8")
    return hmac.new(str(secret).encode("utf-8"), value, hashlib.sha256).hexdigest()


def _consent_secret():
    secret = current_app.config.get("CONSENT_CODE_SECRET") or current_app.config.get(
        "JWT_SECRET_KEY"
    )
    if not secret or len(str(secret)) < 32:
        raise RuntimeError("CONSENT_CODE_SECRET tem de conter pelo menos 32 caracteres.")
    return str(secret)


def _refusal_signature(request_id, expires):
    message = f"refuse:{request_id}:{expires}".encode("utf-8")
    return hmac.new(
        _consent_secret().encode("utf-8"),
        message,
        hashlib.sha256,
    ).hexdigest()


def issue_consent_code(user_id, request_expires_at):
    code = f"{secrets.randbelow(10 ** CONSENT_CODE_LENGTH):0{CONSENT_CODE_LENGTH}d}"
    now = datetime.utcnow()
    ttl_minutes = _positive_setting("CONSENT_CODE_TTL_MINUTES", 15)
    code_hash = _code_hash(user_id, code)
    code_expires_at = min(
        now + timedelta(minutes=ttl_minutes),
        request_expires_at,
    )
    return code, code_hash, code_expires_at


def _smtp_send(recipient, subject, body, html_body=None):
    host = os.environ.get("SMTP_HOST")
    if not host:
        current_app.logger.warning("SMTP_HOST não está configurado; email não enviado.")
        return False

    message = EmailMessage()
    message["To"] = recipient
    message["From"] = os.environ.get("SMTP_FROM", "noreply@alfas.local")
    message["Subject"] = subject
    message.set_content(body)
    if html_body:
        message.add_alternative(html_body, subtype="html")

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


def send_parental_consent_email(consent_request, code):
    expires = int(consent_request.expires_at.replace(tzinfo=timezone.utc).timestamp())
    signature = _refusal_signature(consent_request.id, expires)
    refusal_url = url_for(
        "parental_consent.refuse_consent",
        request_id=consent_request.id,
        expires=expires,
        signature=signature,
        _external=True,
    )
    base_url = os.environ.get("CONSENT_RESPONSE_BASE_URL")
    if base_url:
        refusal_url = base_url.rstrip("/") + url_for(
            "parental_consent.refuse_consent",
            request_id=consent_request.id,
            expires=expires,
            signature=signature,
        )
    body = (
        f"Foi solicitado o consentimento parental para o registo de "
        f"{consent_request.guardian_name}.\n\n"
        f"Referência do pedido: {consent_request.id}\n"
        f"Código de verificação: {code}\n"
        f"O código é válido até {consent_request.code_expires_at.isoformat()} UTC.\n\n"
        "Introduza o código no site para autorizar o registo.\n\n"
        "Se não autoriza este registo, cancele-o aqui:\n"
        f"{refusal_url}\n"
    )
    html_body = render_template(
        "emails/parental_consent.html",
        guardian_name=consent_request.guardian_name,
        request_id=consent_request.id,
        code=code,
        code_expires_at=consent_request.code_expires_at.isoformat(),
        refusal_url=refusal_url,
    )
    return _smtp_send(
        consent_request.guardian_email,
        "Código de consentimento parental - ALFAS",
        body,
        html_body=html_body,
    )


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


def _normalize_decision(decision):
    if not isinstance(decision, str):
        return None
    normalized = decision.strip().lower()
    if normalized in ("granted", "accepted", "accept", "concedido", "aceite"):
        return "granted"
    if normalized in ("refused", "denied", "refuse", "recusado", "negado"):
        return "refused"
    return None


def _apply_decision(consent_request, decision):
    user = db.session.get(User, consent_request.user_id)
    if not user:
        return False

    consent_request.status = "concedido" if decision == "granted" else "recusado"
    consent_request.responded_at = datetime.utcnow()
    user.parental_consent = decision == "granted"
    target_state = "ativo" if decision == "granted" else "recusado"
    user_state = Userstate.query.filter(
        db.func.lower(Userstate.state) == target_state
    ).first()
    if not user_state:
        user_state = Userstate(state=target_state.capitalize())
        db.session.add(user_state)
        db.session.flush()
    user.userstate_id = user_state.id
    db.session.commit()
    return True


@parental_consent_bp.post("/parental-consent/respond")
def respond_consent():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Indique o código e a resposta de consentimento."}), 400

    request_id = data.get("request_id")
    code = data.get("code")
    decision = _normalize_decision(data.get("decision"))
    if (
        not isinstance(request_id, int)
        or isinstance(request_id, bool)
        or request_id <= 0
        or not isinstance(code, str)
        or not re.fullmatch(r"\d{8}", code)
        or decision is None
    ):
        return jsonify({
            "error": "Indique uma referência, um código de 8 dígitos e uma decisão válida."
        }), 400

    expire_pending_consent_requests(current_app._get_current_object())
    try:
        consent_request = db.session.get(ParentalConsentRequest, request_id)
        if not consent_request:
            return jsonify({"error": "Pedido ou código inválido."}), 400
        if consent_request.status == "expirado":
            return jsonify({"error": "O pedido de consentimento expirou."}), 410
        if consent_request.status != "pendente":
            return jsonify({"error": "O pedido de consentimento já foi respondido."}), 409
        if consent_request.failed_attempts >= CONSENT_CODE_MAX_ATTEMPTS:
            return jsonify({
                "error": "Limite de tentativas atingido. Solicite um novo código."
            }), 429
        if (
            consent_request.code_expires_at is None
            or consent_request.code_expires_at <= datetime.utcnow()
        ):
            return jsonify({"error": "O código expirou. Solicite um novo código."}), 410
        if not hmac.compare_digest(
            _code_hash(consent_request.user_id, code),
            consent_request.code_hash or "",
        ):
            consent_request.failed_attempts += 1
            db.session.commit()
            if consent_request.failed_attempts >= CONSENT_CODE_MAX_ATTEMPTS:
                return jsonify({
                    "error": "Limite de tentativas atingido. Solicite um novo código."
                }), 429
            return jsonify({"error": "Código inválido."}), 400

        if not _apply_decision(consent_request, decision):
            return jsonify({"error": "Pedido de consentimento inválido."}), 404
    except RuntimeError:
        db.session.rollback()
        current_app.logger.exception("A chave para os códigos de consentimento não está configurada.")
        return jsonify({"error": "O serviço de consentimento não está configurado."}), 500
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Erro ao guardar resposta de consentimento parental.")
        return jsonify({"error": "Não foi possível guardar a resposta."}), 500

    return jsonify({"status": consent_request.status}), 200


@parental_consent_bp.route(
    "/parental-consent/<int:request_id>/refuse",
    methods=["GET", "POST"],
)
def refuse_consent(request_id):
    expires_value = request.args.get("expires") if request.method == "GET" else request.form.get("expires")
    signature = request.args.get("signature") if request.method == "GET" else request.form.get("signature")
    try:
        expires = int(expires_value)
        expected_signature = _refusal_signature(request_id, expires)
    except (TypeError, ValueError, RuntimeError):
        return Response("Link de recusa inválido ou expirado.", status=400, mimetype="text/plain")

    if not hmac.compare_digest(expected_signature, signature or ""):
        return Response("Link de recusa inválido ou expirado.", status=400, mimetype="text/plain")

    now = datetime.now(timezone.utc)
    if expires <= int(now.timestamp()):
        return Response("O prazo deste pedido terminou.", status=410, mimetype="text/plain")

    expire_pending_consent_requests(current_app._get_current_object())
    consent_request = db.session.get(ParentalConsentRequest, request_id)
    if not consent_request:
        return Response("Pedido de consentimento não encontrado.", status=404, mimetype="text/plain")
    if int(consent_request.expires_at.replace(tzinfo=timezone.utc).timestamp()) != expires:
        return Response("Link de recusa inválido ou expirado.", status=400, mimetype="text/plain")
    if consent_request.status != "pendente":
        return Response("Este pedido já foi respondido ou expirou.", status=409, mimetype="text/plain")

    if request.method == "GET":
        safe_signature = html.escape(signature, quote=True)
        page = (
            "<!doctype html><html lang='pt'><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width, initial-scale=1'>"
            "<title>Cancelar pedido de registo</title>"
            "<main><h1>Cancelar pedido de registo</h1>"
            "<p>Confirma que não autoriza este registo? A conta do menor não será ativada.</p>"
            f"<form method='post'><input type='hidden' name='expires' value='{expires}'>"
            f"<input type='hidden' name='signature' value='{safe_signature}'>"
            "<button type='submit'>Sim, cancelar o registo</button></form></main></html>"
        )
        return Response(page, mimetype="text/html")

    try:
        if not _apply_decision(consent_request, "refused"):
            return Response("Pedido de consentimento não encontrado.", status=404, mimetype="text/plain")
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Erro ao guardar recusa do consentimento parental.")
        return Response("Não foi possível cancelar o registo. Tente novamente.", status=500, mimetype="text/plain")
    return Response(
        "O registo foi cancelado. A conta não será ativada.",
        status=200,
        mimetype="text/plain",
    )


@parental_consent_bp.post("/parental-consent/<int:request_id>/resend")
def resend_consent_code(request_id):
    expire_pending_consent_requests(current_app._get_current_object())
    try:
        consent_request = db.session.get(ParentalConsentRequest, request_id)
        if not consent_request:
            return jsonify({"error": "Pedido de consentimento inválido."}), 404
        if consent_request.status == "expirado":
            return jsonify({"error": "O pedido de consentimento expirou."}), 410
        if consent_request.status != "pendente":
            return jsonify({"error": "O pedido já foi respondido."}), 409

        now = datetime.utcnow()
        cooldown = _positive_setting("CONSENT_CODE_RESEND_COOLDOWN_SECONDS", 300)
        max_resends = _positive_setting("CONSENT_CODE_MAX_RESENDS", 3)
        if consent_request.resend_count >= max_resends:
            return jsonify({"error": "Limite de reenvios atingido."}), 429
        if consent_request.code_sent_at:
            next_send_at = consent_request.code_sent_at + timedelta(seconds=cooldown)
            if next_send_at > now:
                retry_after = int((next_send_at - now).total_seconds()) + 1
                return jsonify({
                    "error": "Aguarde antes de solicitar outro código.",
                    "retry_after_seconds": retry_after,
                }), 429

        code, code_hash, code_expires_at = issue_consent_code(
            consent_request.user_id,
            consent_request.expires_at,
        )
        consent_request.code_hash = code_hash
        consent_request.code_expires_at = code_expires_at
        consent_request.code_sent_at = now
        consent_request.failed_attempts = 0
        consent_request.resend_count += 1
        db.session.commit()

        if not send_parental_consent_email(consent_request, code):
            consent_request.code_sent_at = None
            consent_request.resend_count -= 1
            db.session.commit()
            return jsonify({
                "error": "Não foi possível enviar o email. Tente novamente.",
                "request_id": consent_request.id,
            }), 503
    except RuntimeError:
        db.session.rollback()
        current_app.logger.exception("Configuração inválida para o código de consentimento.")
        return jsonify({"error": "O serviço de consentimento não está configurado."}), 500
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Erro ao reenviar o código de consentimento parental.")
        return jsonify({"error": "Não foi possível reenviar o código."}), 500

    return jsonify({"message": "Novo código enviado."}), 200
