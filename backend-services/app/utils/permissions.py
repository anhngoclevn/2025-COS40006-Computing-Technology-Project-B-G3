from functools import wraps
from flask_jwt_extended import get_jwt_identity
from flask import jsonify
from app.models import User

def role_required(role_name):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            current_user_id = get_jwt_identity()
            user = User.query.get(current_user_id)

            if not user or user.role.name != role_name:
                return jsonify({"msg": "Permission denied"}), 403

            return func(*args, **kwargs)
        return wrapper
    return decorator
