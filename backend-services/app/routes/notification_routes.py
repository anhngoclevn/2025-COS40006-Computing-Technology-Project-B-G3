from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from app.utils.permissions import role_required
from app.services.notification_service import (
    get_notifications_service,
    get_notification_service,
    mark_as_read_service,
    mark_as_unread_service,
    delete_notification_service,
    stream_notifications_service,
    create_notification_service
)

notification_bp = Blueprint("notifications", __name__)

@notification_bp.route("", methods=["POST"])
@jwt_required()
@role_required("admin")
def create_notification():
    data = request.json
    response, status = create_notification_service(data)
    return jsonify(response), status

# ---- Lấy tất cả thông báo ----
@notification_bp.route("", methods=["GET"])
@jwt_required()
@role_required("admin")
def get_notifications():
    response, status = get_notifications_service()
    return jsonify(response), status

# ---- Lấy 1 thông báo theo ID ----
@notification_bp.route("/<id>", methods=["GET"])
@jwt_required()
@role_required("admin")
def get_notification(id):
    response, status = get_notification_service(id)
    return jsonify(response), status

# ---- Đánh dấu đã đọc ----
@notification_bp.route("/<id>/read", methods=["PUT"])
@jwt_required()
@role_required("admin")
def mark_as_read(id):
    response, status = mark_as_read_service(id)
    return jsonify(response), status

# ---- Đánh dấu chưa đọc ----
@notification_bp.route("/<id>/unread", methods=["PUT"])
@jwt_required()
@role_required("admin")
def mark_as_unread(id):
    response, status = mark_as_unread_service(id)
    return jsonify(response), status

# ---- Xóa thông báo ----
@notification_bp.route("/<id>", methods=["DELETE"])
@jwt_required()
@role_required("admin")
def delete_notification(id):
    response, status = delete_notification_service(id)
    return jsonify(response), status

# ---- Stream thông báo (real-time) ----
@notification_bp.route("/stream", methods=["GET"])

def stream_notifications():
    return stream_notifications_service()
