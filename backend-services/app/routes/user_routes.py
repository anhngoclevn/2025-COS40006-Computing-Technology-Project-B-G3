from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.utils.permissions import role_required
from app.services.user_service import create_new_user, get_users, get_avaliable_users, lock_user, unlock_user, bulk_lock_users, bulk_unlock_users, reset_password, bulk_reset_passwords, delete_user, bulk_delete_users, update_user_info

user_bp = Blueprint("user", __name__)

@user_bp.route("", methods=["GET"])
@jwt_required()
@role_required("admin")
def get_users_route():
    current_user_id = get_jwt_identity()

    # Lấy các tham số từ query string
    search = request.args.get("search", None)
    page = int(request.args.get("page", 1))
    page_size = int(request.args.get("page_size", 10))

    # Gọi service để lấy user
    response, status_code = get_users(
        current_user_id=current_user_id,
        search=search,
        page=page,
        page_size=page_size,
    )
    return jsonify(response), status_code

@user_bp.route("/avaliable", methods=["GET"])
@jwt_required()
@role_required("admin")
def get_avaliable_users_route():
    current_user_id = get_jwt_identity()
    # Gọi service để lấy user
    response, status_code = get_avaliable_users(current_user_id=current_user_id)
    return jsonify(response), status_code

@user_bp.route("", methods=["POST"])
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
        email=data.get("email"),
        created_by=current_user_id
    )
    return jsonify(response), status_code

@user_bp.route("/<string:user_id>/lock", methods=["PATCH"])
@jwt_required()
@role_required("admin")
def lock_user_route(user_id):
    response, status_code = lock_user(user_id)
    return jsonify(response), status_code

@user_bp.route("/<string:user_id>/unlock", methods=["PATCH"])
@jwt_required()
@role_required("admin")
def unlock_user_route(user_id):
    response, status_code = unlock_user(user_id)
    return jsonify(response), status_code

@user_bp.route("/bulk-lock", methods=["PATCH"])
@jwt_required()
@role_required("admin")
def bulk_lock_users_route():
    data = request.get_json()
    user_ids = data.get("user_ids", [])
    response, status_code = bulk_lock_users(user_ids)
    return jsonify(response), status_code

@user_bp.route("/bulk-unlock", methods=["PATCH"])
@jwt_required()
@role_required("admin")
def bulk_unlock_users_route():
    data = request.get_json()
    user_ids = data.get("user_ids", [])
    response, status_code = bulk_unlock_users(user_ids)
    return jsonify(response), status_code

@user_bp.route("/<string:user_id>/reset-password", methods=["PATCH"])
def reset_user_password(user_id):
    response, status = reset_password(user_id)
    return jsonify(response), status

@user_bp.route("/bulk-reset-passwords", methods=["PATCH"])
@jwt_required()
@role_required("admin")
def bulk_reset_passwords_route():
    data = request.get_json()
    user_ids = data.get("user_ids", [])
    response, status = bulk_reset_passwords(user_ids)
    return jsonify(response), status

@user_bp.route("/<string:user_id>", methods=["DELETE"])
@jwt_required()
@role_required("admin")
def delete_user_route(user_id):
    response, status_code = delete_user(user_id)
    return jsonify(response), status_code

@user_bp.route("/bulk-delete", methods=["POST"])
@jwt_required()
@role_required("admin")
def bulk_delete_users_route():
    data = request.get_json()
    user_ids = data.get("user_ids", [])
    response, status_code = bulk_delete_users(user_ids)
    return jsonify(response), status_code

@user_bp.route("/<string:user_id>", methods=["PUT"])
@jwt_required()
@role_required("admin")
def update_user_route(user_id):
    data = request.get_json()

    response, status_code = update_user_info(
        user_id = user_id, 
        username = data.get("username"), 
        first_name = data.get("first_name"), 
        last_name = data.get("last_name"), 
        role_id = data.get("role_id"), 
        email = data.get("email")
    )
    return jsonify(response), status_code
