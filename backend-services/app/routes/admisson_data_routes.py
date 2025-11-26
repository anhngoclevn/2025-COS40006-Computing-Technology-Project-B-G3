from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.utils.permissions import role_required
from app.services.admisson_data_service import (
    get_admission_datas,
    get_admission_data,
    create_admission_data,
    update_admission_data,
    delete_admission_data,
    bulk_delete_admission_datas,
    lock_admission_data,
    unlock_admission_data
)

admission_data_bp = Blueprint("admission-data", __name__)

@admission_data_bp.before_request
def handle_options():
    if request.method == "OPTIONS":
        return jsonify({}), 200

@admission_data_bp.route("", methods=["GET", "OPTIONS"])
@jwt_required()
@role_required("admin")
def get_all_data():
    search = request.args.get("search", None)
    page = int(request.args.get("page", 1))
    page_size = int(request.args.get("page_size", 10))

    response, status_code = get_admission_datas(
        search=search,
        page=page,
        page_size=page_size,
    )
    return jsonify(response), status_code


@admission_data_bp.route("/<string:admission_data_id>", methods=["GET", "OPTIONS"])
@jwt_required()
@role_required("admin")
def get_data(admission_data_id):
    response, status_code = get_admission_data(admission_data_id)
    return jsonify(response), status_code


@admission_data_bp.route("", methods=["POST", "OPTIONS"])
@jwt_required()
@role_required("admin")
def add_data():
    current_user_id = get_jwt_identity()
    data = request.get_json()

    response, status_code = create_admission_data(
        category=data.get("category"),
        details=data.get("details"),
        created_by=current_user_id,
        last_modified_by=current_user_id,
    )
    return jsonify(response), status_code


@admission_data_bp.route("/<string:admission_data_id>", methods=["PUT", "OPTIONS"])
@jwt_required()
@role_required("admin")
def update_data(admission_data_id):
    current_user_id = get_jwt_identity()
    data = request.get_json()

    response, status_code = update_admission_data(
        admission_data_id=admission_data_id,
        category=data.get("category"),
        details=data.get("details"),
        last_modified_by=current_user_id,
    )
    return jsonify(response), status_code


@admission_data_bp.route("/<string:admission_data_id>", methods=["DELETE", "OPTIONS"])
@jwt_required()
@role_required("admin")
def delete_data(admission_data_id):
    response, status_code = delete_admission_data(admission_data_id)
    return jsonify(response), status_code


@admission_data_bp.route("/bulk-delete", methods=["POST", "OPTIONS"])
@jwt_required()
@role_required("admin")
def bulk_delete_admission_datas_route():
    data = request.get_json()
    admission_data_ids = data.get("admission_data_ids", [])
    response, status_code = bulk_delete_admission_datas(admission_data_ids)
    return jsonify(response), status_code


# Lock function – thêm người thực hiện
@admission_data_bp.route("/lock/<string:admission_data_id>", methods=["PUT", "OPTIONS"])
@jwt_required()
@role_required("admin")
def lock_data(admission_data_id):
    current_user_id = get_jwt_identity()  # lấy user hiện tại
    response, status_code = lock_admission_data(admission_data_id, user=current_user_id)
    return jsonify(response), status_code


# Unlock function – thêm người thực hiện
@admission_data_bp.route("/unlock/<string:admission_data_id>", methods=["PUT", "OPTIONS"])
@jwt_required()
@role_required("admin")
def unlock_data(admission_data_id):
    current_user_id = get_jwt_identity()  # ✅ lấy user hiện tại
    response, status_code = unlock_admission_data(admission_data_id, user=current_user_id)
    return jsonify(response), status_code

@admission_data_bp.route("/<string:data_id>/toggle-active", methods=["PATCH"])
def toggle_active(data_id):
    data = request.get_json()
    is_active = data.get("is_active", False)
    return toggle_active_status(data_id, is_active)

