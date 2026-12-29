import os
from flask import Flask, jsonify
from flask_cors import CORS
from flask_migrate import Migrate, upgrade
from dotenv import load_dotenv
import mysql.connector
from db import db
from api.auth.register import register_bp
from api.auth.login import auth_bp
from api.auth.logout import logout_bp, start_token_cleanup_scheduler
from api.auth.parental_consent import (
    parental_consent_bp,
    start_consent_cleanup_scheduler,
)
from api.metrics import metrics_bp
from api.public.activities import activities_bp
from api.public.health_areas import health_areas_bp
from api.public.news import news_bp
from api.schoolyears.get_schoolyears import schoolyears_bp
from api.genders.get_genders import genders_bp
from api.users.profile import users_bp
from api.questions import questions_bp
from api.resources import resources_bp, resourcelevels_bp
from api.resources import favorites_bp
import api.users.completed_resources  # noqa: F401  regista a rota no users_bp
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

# Carrega os modelos para o Flask-Migrate reconhecer as tabelas.
from models import (
    Activity,
    Answer,
    Content,
    Contenttype,
    Gender,
    Healtharea,
    News,
    Qastate,
    Question,
    Quiz,
    QuizUser,
    Quiztype,
    Resource,
    Resourcelevel,
    ResourcelevelUser,
    ResourceUser,
    Resourcestate,
    Resourcetype,
    RevokedToken,
    Role,
    RoleUser,
    Schoolyear,
    User,
    Userstate,
    ParentalConsentRequest,
)

load_dotenv()

app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = os.environ.get("JWT_SECRET_KEY")
app.config["CONSENT_CODE_SECRET"] = (
    os.environ.get("CONSENT_CODE_SECRET") or app.config["JWT_SECRET_KEY"]
)
CORS(app)
app.register_blueprint(schoolyears_bp, url_prefix="/api")
app.register_blueprint(genders_bp, url_prefix="/api")
app.register_blueprint(register_bp, url_prefix="/api")
app.register_blueprint(auth_bp, url_prefix="/api/auth")
app.register_blueprint(logout_bp, url_prefix="/api/auth")
app.register_blueprint(parental_consent_bp, url_prefix="/api")
app.register_blueprint(health_areas_bp, url_prefix="/api/public")
app.register_blueprint(news_bp, url_prefix="/api/public")
app.register_blueprint(activities_bp, url_prefix="/api/public")
app.register_blueprint(metrics_bp, url_prefix="/api/metrics")
app.register_blueprint(users_bp, url_prefix="/api/users")
app.register_blueprint(questions_bp, url_prefix="/api")
app.register_blueprint(resources_bp, url_prefix="/api")
app.register_blueprint(resourcelevels_bp, url_prefix="/api")
app.register_blueprint(favorites_bp, url_prefix="/api")

limiter = Limiter(
    get_remote_address,
    app=app,
    storage_uri="memory://",
)
limiter.limit("5 per minute")(auth_bp)
limiter.limit("5 per minute")(register_bp)
limiter.limit("5 per minute")(parental_consent_bp)


@app.errorhandler(429)
def ratelimit_handler(e):
    return jsonify({"error": "Demasiadas tentativas. Tente novamente dentro de 1 minuto."}), 429


@app.get("/api/hello")
def hello():
    return jsonify({"message": "Hello World!"})


# TODO: Usar db/connect.py para respeitar o DRY

# config db for mysql
db_user = os.environ.get("DB_USERNAME")
db_password = os.environ.get("DB_PASSWORD")
db_host = os.environ.get("DB_HOST", "127.0.0.1")
db_port = os.environ.get("DB_PORT", "3306")
db_database = os.environ.get("DB_DATABASE")


def ensure_database_exists():
    if not db_database:
        raise RuntimeError("DB_DATABASE must be set before starting the application.")

    connection = mysql.connector.connect(
        host=db_host,
        port=int(db_port),
        user=db_user,
        password=db_password,
    )
    try:
        database_name = db_database.replace("`", "``")
        with connection.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{database_name}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
    finally:
        connection.close()


ensure_database_exists()

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"mysql+pymysql://{db_user}:{db_password}@{db_host}:{db_port}/{db_database}"
)

db.init_app(app)

migrate = Migrate(app, db)
start_token_cleanup_scheduler(app)
start_consent_cleanup_scheduler(app)


if __name__ == "__main__":
    with app.app_context():
        upgrade(directory=os.path.join(os.path.dirname(__file__), "migrations"))
    app.run(debug=True, port=5000)
