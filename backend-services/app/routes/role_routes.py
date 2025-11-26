from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.utils.permissions import role_required
from app.services.role_services import get_all_roles

role_bp = Blueprint("role", __name__)

@role_bp.route("", methods=["GET"])
@jwt_required()
@role_required("admin")
def handle_get_all_roles():
    # Gọi service fetch roles
    response, status_code = get_all_roles()
    return jsonify(response), status_code