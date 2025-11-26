from bson.objectid import ObjectId
from bson.errors import InvalidId
from datetime import datetime
from app.extensions import mongo
from app.utils.data_serialize_helper import (
    serialize_mongo_data,
    serialize_admission_details,
    deserialize_admission_details,
)
from app.extensions import admission_collection

# ✅ Import thêm Pinecone sync helpers
from app.services.chatbot_service import upsert_to_pinecone, delete_from_pinecone


def get_admission_datas(search: str = "", page: int = 1, page_size: int = 10):
    query = {}
    if search:
        query = {"$or": [{"category": {"$regex": search, "$options": "i"}}]}

    try:
        collection = admission_collection()
        skip = (page - 1) * page_size
        cursor = (
            collection.find(query, {"embedding": 0})
            .sort("category", 1)
            .skip(skip)
            .limit(page_size)
        )

        data = []
        for d in cursor:
            doc = serialize_mongo_data(d)
            doc["details"] = serialize_admission_details(d.get("details"))
            doc["is_active"] = d.get("is_active", True)
            data.append(doc)

        total = collection.count_documents(query)

        return {
            "status": "success",
            "admission-datas": data,
            "total": total,
            "page": page,
            "page_size": page_size,
        }, 200
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500


def get_admission_data(id):
    try:
        collection = admission_collection()
        data = collection.find_one({"_id": ObjectId(id)}, {"embedding": 0})

        if not data:
            return {"status": "error", "message": "Data not found"}, 404

        doc = serialize_mongo_data(data)
        doc["details"] = serialize_admission_details(data.get("details"))
        doc["is_active"] = data.get("is_active", True)

        return {"status": "success", "data": doc}, 200
    except InvalidId:
        return {"status": "error", "message": "Invalid ID"}, 400
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500


def create_admission_data(category: str, details: str, created_by: str, last_modified_by: str):
    try:
        collection = admission_collection()
        details_array = deserialize_admission_details(details)
        now = datetime.utcnow()

        data = {
            "category": category,
            "details": details_array,
            "created_by": created_by,
            "last_modified_by": last_modified_by,
            "created_at": now,
            "last_modified_at": now,
            "is_active": True,  # ✅ luôn active khi tạo mới
        }

        result = collection.insert_one(data)
        admission_data_response = serialize_mongo_data({**data, "_id": result.inserted_id})
        admission_data_response["details"] = "\n".join(details_array)

        # ✅ Đẩy data lên Pinecone nếu đang active
        upsert_to_pinecone({**data, "_id": result.inserted_id})

        return {
            "status": "success",
            "message": "Admission data created successfully",
            "admission_data": admission_data_response,
        }, 201
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500


def update_admission_data(admission_data_id: str, category: str = None, details: str = None, last_modified_by: str = None):
    try:
        collection = admission_collection()
        update_fields = {}
        if category is not None:
            update_fields["category"] = category
        if details is not None:
            update_fields["details"] = deserialize_admission_details(details)
        if last_modified_by is not None:
            update_fields["last_modified_by"] = last_modified_by

        update_fields["last_modified_at"] = datetime.utcnow()

        result = collection.update_one({"_id": ObjectId(admission_data_id)}, {"$set": update_fields})

        if result.matched_count == 0:
            return {"status": "error", "message": "Data not found"}, 404

        updated_doc = collection.find_one({"_id": ObjectId(admission_data_id)}, {"embedding": 0})
        doc = serialize_mongo_data(updated_doc)
        doc["details"] = "\n".join(updated_doc.get("details", []))
        doc["is_active"] = updated_doc.get("is_active", True)

        # ✅ Nếu data vẫn active → cập nhật lại embedding trong Pinecone
        if updated_doc.get("is_active", False):
            upsert_to_pinecone(updated_doc)

        return {
            "status": "success",
            "message": "Admission data updated successfully",
            "admission_data": doc,
        }, 200

    except InvalidId:
        return {"status": "error", "message": "Invalid ID"}, 400
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500


def delete_admission_data(admission_data_id):
    try:
        collection = admission_collection()
        data_to_delete = collection.find_one({"_id": ObjectId(admission_data_id)}, {"embedding": 0})
        if not data_to_delete:
            return {"status": "error", "message": "Data not found"}, 404

        # Xóa vector trong Pinecone trước
        delete_from_pinecone(admission_data_id)

        result = collection.delete_one({"_id": ObjectId(admission_data_id)})
        if result.deleted_count == 0:
            return {"status": "error", "message": "Data not found"}, 404

        return {"status": "success", "message": "Admission data deleted successfully"}, 200

    except InvalidId:
        return {"status": "error", "message": "Invalid ID"}, 400
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500

def bulk_delete_admission_datas(admission_data_ids):
    try:
        collection = admission_collection()
        # Lặp qua từng ID để đảm bảo xóa vector trên Pinecone
        for admission_data_id in admission_data_ids:
            try:
                delete_from_pinecone(admission_data_id)
                collection.delete_one({"_id": ObjectId(admission_data_id)})
            except InvalidId:
                continue  # Bỏ qua ID lỗi định dạng

        return {
            "status": "success",
            "message": "Selected admission data deleted successfully",
        }, 200
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500


def lock_admission_data(admission_data_id, user=None):
    try:
        collection = admission_collection()
        update_fields = {
            "is_active": False,
            "last_modified_at": datetime.utcnow(),
        }
        if user:
            update_fields["last_modified_by"] = user

        result = collection.update_one(
            {"_id": ObjectId(admission_data_id)},
            {"$set": update_fields},
        )

        if result.matched_count == 0:
            return {"status": "error", "message": "Data not found"}, 404

        updated_doc = collection.find_one({"_id": ObjectId(admission_data_id)})
        doc = serialize_mongo_data(updated_doc)
        doc["details"] = serialize_admission_details(updated_doc.get("details"))
        doc["is_active"] = updated_doc.get("is_active", False)

        # ✅ Khi lock → xóa khỏi Pinecone
        delete_from_pinecone(admission_data_id)

        return {
            "status": "success",
            "message": "Data locked successfully",
            "admission_data": doc,
        }, 200
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500


def unlock_admission_data(admission_data_id, user=None):
    try:
        collection = admission_collection()
        update_fields = {
            "is_active": True,
            "last_modified_at": datetime.utcnow(),
        }
        if user:
            update_fields["last_modified_by"] = user

        result = collection.update_one(
            {"_id": ObjectId(admission_data_id)},
            {"$set": update_fields},
        )

        if result.matched_count == 0:
            return {"status": "error", "message": "Data not found"}, 404

        updated_doc = collection.find_one({"_id": ObjectId(admission_data_id)})
        doc = serialize_mongo_data(updated_doc)
        doc["details"] = serialize_admission_details(updated_doc.get("details"))
        doc["is_active"] = updated_doc.get("is_active", True)

        # ✅ Khi unlock → upsert lại Pinecone
        upsert_to_pinecone(updated_doc)

        return {
            "status": "success",
            "message": "Data unlocked successfully",
            "admission_data": doc,
        }, 200
    except Exception as e:
        return {"status": "error", "message": str(e)}, 500

def toggle_active_status(data_id, is_active):
    # Cập nhật trạng thái trong MongoDB
    admission_collection.update_one(
        {"_id": ObjectId(data_id)},
        {"$set": {"available": is_active}}
    )

    # Lấy lại dữ liệu
    data = admission_collection.find_one({"_id": ObjectId(data_id)})

    if not data:
        return {"message": "Data not found"}, 404

    if is_active:
        # Nếu active = True → đưa lại vào Pinecone
        upsert_to_pinecone(str(data["_id"]), data["category"], data["details"])
    else:
        # Nếu active = False → xóa khỏi Pinecone
        delete_from_pinecone(str(data["_id"]))

    return {"message": f"Data {'activated' if is_active else 'locked'} successfully"}