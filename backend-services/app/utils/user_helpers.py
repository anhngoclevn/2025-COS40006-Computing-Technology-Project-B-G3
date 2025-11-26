from app.extensions import db
from app.models import User

def get_username_from_id(user_id: str) -> str:
    if not user_id:
        return ""
    user = db.session.query(User).filter_by(id=user_id).first()
    if user:
        return user.username
    return user_id  # fallback: vẫn trả id nếu user không tồn tại
