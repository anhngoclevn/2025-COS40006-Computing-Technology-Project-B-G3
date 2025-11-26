from bson import ObjectId
from app.extensions import mongo, db
from app.models.user import User
from app.models.role import Role
import json, time
from datetime import datetime, timezone
from flask import Response, stream_with_context
from app.utils.email_utils import send_email_notification


def serialize_doc(doc):
    if "_id" in doc:
        doc["_id"] = str(doc["_id"])
    if "time" in doc and isinstance(doc["time"], datetime):
        doc["time"] = doc["time"].isoformat()
    return doc


# ---- Tạo notification + gửi mail ----


def create_notification_service(data):
    try:
        message = data.get("message")
        conversation_id = data.get("conversationId")
        message_text = data.get("messageText")

        if not message:
            return {"msg": "Thiếu dữ liệu"}, 400

        new_notification = {
            "message": message,
            "messageText": message_text,
            "conversationId": conversation_id,
            "status": "unread",
            "time": datetime.now(timezone.utc).isoformat()
        }

        mongo.db["notification"].insert_one(new_notification)

        admins_supporters = (
            db.session.query(User)
            .join(Role, User.role_id == Role.id)
            .filter(Role.name.in_(["admin", "supporter"]))
            .all()
        )
        emails = [u.email for u in admins_supporters if u.email]

        if emails:
            send_email_notification(
                to_emails=emails,
                subject="Bạn có thông báo mới",
                body=f"""
                    <h3>{message}</h3>
                    <p><b>Câu hỏi:</b> {message_text}</p>
                    <p>Thời gian: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')} UTC</p>
                """
            )

        return {"msg": "Notification created & emails sent"}, 201

    except Exception as e:
        return {"msg": str(e)}, 500


# ---- Lấy tất cả thông báo ----
def get_notifications_service():
    try:
        notifications = mongo.db["notification"].find().sort("time", -1)
        return [serialize_doc(n) for n in notifications], 200
    except Exception as e:
        return {"error": str(e)}, 500


# ---- Lấy 1 thông báo theo ID ----
def get_notification_service(id):
    try:
        notif = mongo.db["notification"].find_one({"_id": ObjectId(id)})
        if not notif:
            return {"error": "Không tìm thấy thông báo"}, 404
        return serialize_doc(notif), 200
    except Exception as e:
        return {"error": str(e)}, 500


# ---- Đánh dấu đã đọc ----
def mark_as_read_service(id):
    try:
        result = mongo.db["notification"].update_one(
            {"_id": ObjectId(id)}, {"$set": {"status": "read"}}
        )
        if result.matched_count == 0:
            return {"error": "Không tìm thấy thông báo"}, 404
        return {"message": "Đã đánh dấu đã đọc"}, 200
    except Exception as e:
        return {"error": str(e)}, 500


# ---- Đánh dấu chưa đọc (KHÔNG gửi mail nữa) ----
def mark_as_unread_service(id):
    try:
        notif = mongo.db["notification"].find_one({"_id": ObjectId(id)})
        if not notif:
            return {"error": "Không tìm thấy thông báo"}, 404

        mongo.db["notification"].update_one(
            {"_id": ObjectId(id)}, {"$set": {"status": "unread"}}
        )

        return {"message": "Marked as unread"}, 200
    except Exception as e:
        return {"error": str(e)}, 500


# ---- Xóa thông báo ----
def delete_notification_service(id):
    try:
        result = mongo.db["notification"].delete_one({"_id": ObjectId(id)})
        if result.deleted_count == 0:
            return {"error": "Không tìm thấy thông báo"}, 404
        return {"message": "Xóa thành công"}, 200
    except Exception as e:
        return {"error": str(e)}, 500


# ---- Stream thông báo (Server-Sent Events) ----
def stream_notifications_service():
    try:
        def event_stream():
            while True:
                try:
                    notis = list(
                        mongo.db["notification"].find().sort("time", -1)
                    )
                    for n in notis:
                        n["_id"] = str(n["_id"])
                    yield f"data: {json.dumps(notis, default=str)}\n\n"
                except Exception as e:
                    yield f"data: {json.dumps({'error': str(e)})}\n\n"
                time.sleep(1)

        return Response(stream_with_context(event_stream()), mimetype="text/event-stream")

    except Exception as e:
        return Response(
            f"data: {json.dumps({'error': str(e)})}\n\n",
            mimetype="text/event-stream"
        )
