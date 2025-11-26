import os


class Config:
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "SQLALCHEMY_DATABASE_URI",
        "postgresql://postgres:12345678@localhost/swb-admission-db",
    )
    MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
    MONGO_DBNAME = os.environ.get("MONGO_DBNAME", "swb-admission-db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "super-secret-key")
    JWT_ACCESS_TOKEN_EXPIRES = int(os.environ.get("JWT_ACCESS_TOKEN_EXPIRES", 900))
    JWT_REFRESH_TOKEN_EXPIRES = int(os.environ.get("JWT_REFRESH_TOKEN_EXPIRES", 2592000))
    JWT_BLACKLIST_ENABLED = os.environ.get("JWT_BLACKLIST_ENABLED", "true").lower() == "true"
    JWT_BLACKLIST_TOKEN_CHECKS = ["access"]
    DEFAULT_PASSWORD = os.environ.get("DEFAULT_PASSWORD", "12345678")
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
    PINECONE_API_KEY = os.environ.get("PINECONE_API_KEY", "")
    CORS_ALLOW_ORIGINS = [
        origin.strip()
        for origin in os.environ.get(
            "CORS_ALLOW_ORIGINS",
            "http://127.0.0.1:5500,http://127.0.0.1:5501,http://localhost:5173,http://127.0.0.1:5173,http://localhost:8080,http://127.0.0.1:8080",
        ).split(",")
        if origin.strip()
    ]