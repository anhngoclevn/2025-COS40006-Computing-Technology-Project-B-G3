from bson.objectid import ObjectId
from datetime import datetime, timedelta
from app.extensions import mongo

def to_iso(val):
    if isinstance(val, datetime):
        return val.isoformat()
    if isinstance(val, dict) and "$date" in val:
        return val["$date"]
    return val

def serialize_doc(doc):
    if "_id" in doc:
        doc["_id"] = str(doc["_id"])
    if "timestamp" in doc:
        doc["timestamp"] = to_iso(doc["timestamp"])
    if "startTime" in doc:
        doc["startTime"] = to_iso(doc["startTime"])
    if "messages" in doc and isinstance(doc["messages"], list):
        for msg in doc["messages"]:
            if "time" in msg:
                msg["time"] = to_iso(msg["time"])
    return doc


# ---- Service functions ----
def get_conversations_service():
    try:
        conversations = mongo.db["conversations"]
        ten_days_ago = datetime.now() - timedelta(days=10)
        data = list(conversations.find({"timestamp": {"$gte": ten_days_ago}}))
        serialized = [serialize_doc(item) for item in data]
        return serialized, 200
    except Exception as e:
        return {"error": str(e)}, 500


def get_conversation_service(conv_id):
    try:
        conversations = mongo.db["conversations"]
        conv = conversations.find_one({"_id": ObjectId(conv_id)})
        if not conv:
            return {"error": "Không tìm thấy hội thoại"}, 404
        return serialize_doc(conv), 200
    except Exception as e:
        return {"error": str(e)}, 500


def delete_conversation_service(conv_id):
    try:
        conversations = mongo.db["conversations"]
        result = conversations.delete_one({"_id": ObjectId(conv_id)})
        if result.deleted_count == 0:
            return {"error": "Không tìm thấy hội thoại"}, 404
        return {"message": "Xóa hội thoại thành công!"}, 200
    except Exception as e:
        return {"error": str(e)}, 500


def get_dashboard_stats_service():
    try:
        conversations = mongo.db["conversations"]
        cursor = conversations.find({})
        total_conversations = 0
        total_questions = 0
        total_messages = 0

        for conv in cursor:
            messages = conv.get("messages", [])
            total_conversations += 1
            total_messages += len(messages)
            total_questions += sum(1 for msg in messages if msg.get("role") == "user")

        bot_answers = total_messages // 2

        notifications = mongo.db["notification"]
        failed_answers = notifications.count_documents(
            {"message": "Bot không trả lời được câu hỏi"}
        )

        answered_success = max(bot_answers - failed_answers, 0)
        failed_answers = min(failed_answers, bot_answers)

        if bot_answers > 0:
            answered_percent = round((answered_success / bot_answers) * 100, 2)
            failed_percent = round((failed_answers / bot_answers) * 100, 2)
        else:
            answered_percent = 0.0
            failed_percent = 0.0

        response = {
            "total_conversations": total_conversations,
            "total_questions": total_questions,
            "bot_answers": bot_answers,
            "failed_notifications": failed_answers,
            "answer_rate": {
                "answered": answered_success,
                "failed": failed_answers,
                "answered_percent": answered_percent,
                "failed_percent": failed_percent,
            },
        }

        return response, 200
    except Exception as e:
        return {"error": str(e)}, 500