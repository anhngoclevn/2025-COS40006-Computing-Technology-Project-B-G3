from flask import Blueprint, request, jsonify
from datetime import datetime
from bson import ObjectId
from app.extensions import conversations_collection
from app.services.chatbot_service import chat_logic, get_all_categories_service
import traceback

chatbot_bp = Blueprint("chatbot", __name__)

@chatbot_bp.route("/start", methods=["POST", "OPTIONS"])
def start_conversation():
    # Handle CORS preflight early to avoid attempting to parse JSON from an empty request
    if request.method == "OPTIONS":
        return jsonify({}), 200

    data = request.get_json(silent=True) or {}
    name = data.get("name", "").strip()
    phone = data.get("phone", "").strip()
    email = data.get("email", "").strip()

    if not name or not phone or not email:
        return jsonify({"error": "Thiếu thông tin"}), 400

    now = datetime.now()
    conversation = {
        "user": {"name": name, "phone": phone, "email": email},
        "messages": [],
        "startTime": now,
        "timestamp": now
    }
    result = conversations_collection().insert_one(conversation)
    return jsonify({"conversationId": str(result.inserted_id)})


@chatbot_bp.route("", methods=["POST", "OPTIONS"])
def chat():
    # Handle CORS preflight early to avoid attempting to parse JSON from an empty request
    if request.method == "OPTIONS":
        return jsonify({}), 200

    data = request.get_json(silent=True) or {}
    conversation_id = data.get("conversationId")
    prompt = data.get("prompt", "").strip()

    if not conversation_id or not prompt:
        return jsonify({"error": "Thiếu dữ liệu"}), 400

    try:
        try:
            ObjectId(conversation_id)
        except Exception:
            return jsonify({"error": "conversationId không hợp lệ"}), 400

        result = chat_logic(conversation_id, prompt)

        if isinstance(result, dict):
            return jsonify({
                "response": result.get("answer", "Xin lỗi, tôi chưa có câu trả lời."),
                "suggestions": result.get("suggestions", [])
            })
        else:
            return jsonify({"response": result})

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": f"Lỗi server: {str(e)}"}), 500


# @chatbot_bp.route("/categories", methods=["GET"])
# def get_categories():
#     return get_all_categories_service()
