from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from app.utils.permissions import role_required
from app.services.conversation_service import (
    get_conversations_service,
    get_conversation_service,
    delete_conversation_service,
    get_dashboard_stats_service,
)

conversation_bp = Blueprint("conversation", __name__)

@conversation_bp.route("/conversations", methods=["GET"])
@jwt_required()
@role_required("admin")
def get_conversations():
    response, status = get_conversations_service()
    return jsonify(response), status


@conversation_bp.route("/conversations/<id>", methods=["GET"])
@jwt_required()
@role_required("admin")
def get_conversation(id):
    response, status = get_conversation_service(id)
    return jsonify(response), status


@conversation_bp.route("/conversations/<id>", methods=["DELETE"])
@jwt_required()
@role_required("admin")
def delete_conversation(id):
    response, status = delete_conversation_service(id)
    return jsonify(response), status


@conversation_bp.route("/dashboard", methods=["GET"])
@jwt_required()
@role_required("admin")
def get_dashboard_stats():
    response, status = get_dashboard_stats_service()
    return jsonify(response), status
