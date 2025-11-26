from flask import Flask
from flask_cors import CORS

from config import Config
from app.extensions import db, jwt, migrate, mongo
from app.models import *
from app.routes import (
    auth_bp,
    user_bp,
    role_bp,
    admission_data_bp,
    conversation_bp,
    notification_bp,
    chatbot_bp,
)

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    cors_origins = app.config.get("CORS_ALLOW_ORIGINS", [])
    CORS(
        app,
        resources={r"/*": {"origins": cors_origins}},
        supports_credentials=True,
    )
    
    # PostgreSQL
    db.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db)

    # MongoDB
    mongo.init_app(app)

    # Blueprints
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(user_bp, url_prefix="/users")
    app.register_blueprint(role_bp, url_prefix="/roles")
    app.register_blueprint(admission_data_bp, url_prefix="/admission-data")
    app.register_blueprint(conversation_bp, url_prefix="/conversation")
    app.register_blueprint(notification_bp, url_prefix="/notifications")
    app.register_blueprint(chatbot_bp, url_prefix="/chat")


    return app
