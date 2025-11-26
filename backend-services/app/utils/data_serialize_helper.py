from datetime import datetime
from app.utils.user_helpers import get_username_from_id

def serialize_mongo_data(doc: dict):
    """Chuyển ObjectId + datetime sang string, đổi _id thành id và resolve username"""
    if not doc:
        return None

    data = doc.copy()
    data["id"] = str(data.pop("_id", ""))

    # Chuyển user_id sang username nếu có
    for key in ["created_by", "last_modified_by"]:
        if key in data and data[key]:
            data[key] = get_username_from_id(str(data[key]))

    # Chuyển datetime sang ISO string
    for key in ["created_at", "last_modified_at"]:
        if key in data and isinstance(data[key], datetime):
            data[key] = data[key].isoformat()

    return data

def serialize_admission_details(details: list) -> str:
    """
    Chuyển details từ list sang string, mỗi phần tử trên một dòng.
    Nếu details không phải list, ép về string.
    """
    if isinstance(details, list):
        return "\n".join(str(d) for d in details)
    elif details is None:
        return ""
    else:
        return str(details)
    
def deserialize_admission_details(details_text: str) -> list:
    """
    Chia một chuỗi nhiều dòng thành list để lưu vào DB
    Mỗi dòng là một phần tử trong array, bỏ dòng rỗng
    """
    if not details_text:
        return []
    return [line.strip() for line in details_text.splitlines() if line.strip()]

