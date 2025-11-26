from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services.auth_service import *
from app.utils.permissions import role_required
from app.models.user import User

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/login", methods=["POST"])
def login_user():
    data = request.get_json()
    response, status_code = authenticate_user(
        username=data.get("username"),
        password=data.get("password"),
    )
    return jsonify(response), status_code


@auth_bp.route("/refresh-token", methods=["POST"])
def refresh():
    data = request.get_json()
    response, status_code = refresh_access_token(
        data["refresh_token"]
    )
    return jsonify(response), status_code


@auth_bp.route("/create-user", methods=["POST"])
@jwt_required()
@role_required("admin")
def create_user():
    current_user_id = get_jwt_identity()

    data = request.get_json()

    # Gọi service để tạo user
    response, status_code = create_new_user(
        username=data.get("username"),
        first_name=data.get("first_name"),
        last_name=data.get("last_name"),
        role_id=data.get("role_id"),
        created_by=current_user_id
    )
    return jsonify(response), status_code


@auth_bp.route("/logout", methods=["POST"])
@jwt_required()
def logout_user():
    current_user_id = get_jwt_identity()
    response, status_code = logout_user_service(current_user_id)
    return jsonify(response), status_code


@auth_bp.route("/change-password", methods=["POST"])
@jwt_required()
def change_user_password():
    current_user_id = get_jwt_identity()
    
    data = request.get_json()

    response, status_code = change_password_service(
        user_id=current_user_id,
        current_password=data.get("current_password"),
        new_password=data.get("new_password"),
        confirm_password=data.get("confirm_password")
    )
    return jsonify(response), status_code

@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_current_user():
    current_user_id = get_jwt_identity()
    response, status_code = get_user_profile(current_user_id)
    return jsonify(response), status_code

@auth_bp.route("/me", methods=["PUT"])
@jwt_required()
def update_current_user():
    current_user_id = get_jwt_identity()
    data = request.get_json()

    response, status_code = update_user_profile(
        user_id=current_user_id,
        first_name=data.get("first_name"),
        last_name=data.get("last_name"),
        email=data.get("email")
    )
    return jsonify(response), status_code