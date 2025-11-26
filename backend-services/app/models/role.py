import uuid
from app.extensions import db

class Role(db.Model):
    __tablename__ = "roles"

    id = db.Column(db.String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(50), unique=True, nullable=False)