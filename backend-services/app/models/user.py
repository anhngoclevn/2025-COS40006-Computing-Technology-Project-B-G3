from app.extensions import db
import uuid
from passlib.hash import bcrypt
from datetime import datetime

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.String, primary_key=True, default=lambda: str(uuid.uuid4()))
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role_id = db.Column(db.String, db.ForeignKey("roles.id"))  # giả sử bạn có bảng roles
    email = db.Column(db.String(120), unique=True, nullable=True)
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.String, db.ForeignKey("users.id"), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    must_change_password = db.Column(db.Boolean, default=True)

    # Relationship
    role = db.relationship("Role", backref="users", lazy=True)
    creator = db.relationship(
        "User", # quan hệ tới cùng class
        remote_side=[id], # chỉ định khóa chính ở xa
        backref="created_users", # 1 người có thể tạo nhiều người dùng
        lazy=True
    )

    def set_password(self, password):
        self.password_hash = bcrypt.hash(password)

    def check_password(self, password):
        return bcrypt.verify(password, self.password_hash)


class RefreshToken(db.Model):
    __tablename__ = "refresh_tokens"

    token = db.Column(db.String, primary_key=True, nullable=False)
    user_id = db.Column(db.String, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expired_at = db.Column(db.DateTime, nullable=False)
    revoked = db.Column(db.Boolean, default=False)

    # Relationship
    user = db.relationship("User", backref="refresh_tokens", lazy=True)
