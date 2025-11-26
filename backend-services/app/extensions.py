from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from pymongo import MongoClient

db = SQLAlchemy()
jwt = JWTManager()
migrate = Migrate()


# --- MongoDB wrapper ---
class MongoDB:
    def __init__(self):
        self.client = None
        self.db = None

    def init_app(self, app):
        mongo_uri = app.config.get("MONGO_URI")  # ví dụ: "mongodb://localhost:27017"
        mongo_dbname = app.config.get("MONGO_DBNAME")  # tên database
        self.client = MongoClient(mongo_uri)
        self.db = self.client[mongo_dbname]

        # Gắn vào app để truy cập nếu cần
        app.mongo_client = self.client
        app.mongo_db = self.db


# Tạo instance giống SQLAlchemy
mongo = MongoDB()

def get_db():
    return mongo

# --- Collection getters ---
def conversations_collection():
    return mongo.db["conversations"]

def notifications_collection():
    return mongo.db["notification"]

def admission_collection():
    return mongo.db["admission-data"]
