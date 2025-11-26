from app.models.user import User, RefreshToken
from flask import current_app
from app.extensions import db
from flask_jwt_extended import create_access_token
from app.utils.security import generate_refresh_token
from datetime import datetime, timedelta

def authenticate_user(username, password):
    if not username or not password:
        return {"message": "Username and password are required"}, 400
    user = User.query.filter_by(username=username).first()
    # Trường hợp không tồn tại user
    if not user:
        return {"message": "User does not exist"}, 404
    # Trường hợp user bị vô hiệu hóa
    if not user.is_active:
        return {"message": "User is inactive"}, 403
    # Trường hợp mật khẩu sai
    if not user.check_password(password):
        return {"message": "Incorrect username or password"}, 401
    
    # Revoke tất cả refresh token chưa bị thu hồi
    RefreshToken.query.filter_by(user_id=user.id, revoked=False).update({"revoked": True})
    db.session.commit()

    # Tạo access token
    access_token = create_access_token(
        identity=user.id,
        fresh=True,
        additional_claims={
            "role": user.role.name if user.role else None,
        }
    )
    # Tạo refresh token và lưu
    refresh_token_str = generate_refresh_token()
    while RefreshToken.query.filter_by(token=refresh_token_str).first():
        refresh_token_str = generate_refresh_token()
    refresh_token = RefreshToken(
        user_id=user.id,
        token=refresh_token_str,
        created_at=datetime.utcnow(),
        expired_at=datetime.utcnow() + timedelta(days=7), # Giả sử refresh token có hiệu lực 7 ngày
        revoked=False
    )

    db.session.add(refresh_token)
    db.session.commit()

    return {
        "access_token": access_token,
        "refresh_token": refresh_token_str,
        "must_change_password": user.must_change_password  # client biết để redirect
    }, 200

def refresh_access_token(refresh_token_str):
    if not refresh_token_str:
        return {"message": "Refresh token is required"}, 400
    token = RefreshToken.query.filter_by(token=refresh_token_str).first()
    # Token không tồn tại
    if not token:
        return {"message": "Invalid refresh token"}, 404
    # Token đã bị thu hồi
    if token.revoked:
        return {"message": "Refresh token has been revoked"}, 403
    # Token đã hết hạn
    if token.expired_at and token.expired_at < datetime.utcnow():
        user = token.user
        return {"message": "Refresh token has expired"}, 401
    
    user = token.user

    if not user or not user.is_active:
        return {"message": "Associated user is inactive or does not exist"}, 403
    # Revoke token cũ
    token.revoked = True
    db.session.commit()
    # Tạo refresh token mới
    new_token_str = generate_refresh_token()
    while RefreshToken.query.filter_by(token=new_token_str).first():
        new_token_str = generate_refresh_token()
    new_token = RefreshToken(
        user_id=token.user_id,
        token=new_token_str,
        created_at=datetime.utcnow(),
        expired_at=datetime.utcnow() + timedelta(seconds=current_app.config["JWT_REFRESH_TOKEN_EXPIRES"])
    )
    db.session.add(new_token)
    db.session.commit()
    # Tạo access token mới
    access_token = create_access_token(
        identity=token.user_id,
        fresh=False,
    )
    return {
        "access_token": access_token,
        "refresh_token": new_token_str
    }, 200


def create_new_user(username, first_name, last_name, role_id, created_by):
    # Validate input
    if not username or not username.strip():
        return {"message": "Username is required"}, 400
    if not first_name or not first_name.strip():
        return {"message": "First name is required"}, 400
    if not last_name or not last_name.strip():
        return {"message": "Last name is required"}, 400
    if not role_id:
        return {"message": "Role ID is required"}, 400
    # Check if user exists
    if User.query.filter_by(username=username).first():
        return {"message": "User already exists"}, 400

    new_user = User(
        username=username,
        first_name=first_name,
        last_name=last_name,
        role_id=role_id,
        created_by=created_by,
        must_change_password=True,  # bắt buộc đổi mật khẩu lần đầu
        is_active=True,
        created_at=datetime.utcnow()
    )
    new_user.set_password(current_app.config["DEFAULT_PASSWORD"])  # Sử dụng mật khẩu mặc định từ config

    db.session.add(new_user)
    db.session.commit()

    return {
        "message": "User created successfully",
        "user": {
            "id": new_user.id,
            "username": new_user.username,
            "first_name": new_user.first_name,
            "last_name": new_user.last_name,
            "role": new_user.role.name if new_user.role else None
        }
    }, 201

def logout_user_service(user_id):
    user = User.query.get(user_id)

    if not user:
        return {"message": "User not found"}, 404

    # Revoke toàn bộ refresh token chưa bị thu hồi
    RefreshToken.query.filter_by(user_id=user.id, revoked=False).update({"revoked": True})
    db.session.commit()

    return {"message": "Logout successful"}, 200

def change_password_service(user_id, current_password, new_password, confirm_password):
    user = User.query.get(user_id)

    if not user:
        return {"message": "User not found"}, 404

    if not current_password or not new_password or not confirm_password:
        return {"message": "All password fields are required"}, 400

    if not user.check_password(current_password):
        return {"message": "Current password is incorrect"}, 401

    if new_password != confirm_password:
        return {"message": "New password and confirm password do not match"}, 400

    if current_password == new_password:
        return {"message": "New password must be different from current password"}, 400

    user.set_password(new_password)
    user.must_change_password = False
    db.session.commit()

    return {"message": "Password changed successfully"}, 200


def get_user_profile(user_id):
    user = User.query.get(user_id)

    if not user or not user.is_active:
        return {"message": "User not found or inactive"}, 404

    return {
        "id": user.id,
        "username": user.username,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "email": user.email,
        "role": user.role.name if user.role else None,
        "must_change_password": user.must_change_password,
        "is_active": user.is_active,
    }, 200

def update_user_profile(user_id, first_name=None, last_name=None, email=None):
    user = User.query.get(user_id)

    if not user or not user.is_active:
        return {"message": "User not found or inactive"}, 404

    if first_name is not None:
        if not first_name.strip():
            return {"message": "First name cannot be empty"}, 400
        user.first_name = first_name.strip()

    if last_name is not None:
        if not last_name.strip():
            return {"message": "Last name cannot be empty"}, 400
        user.last_name = last_name.strip()

    if email is not None:
        # if not email.strip():
        #     return {"message": "Email cannot be empty"}, 400
        
        # Nếu cần validate format email thì thêm regex check ở đây
        existing_email = User.query.filter(User.email == email.strip(), User.id != user_id).first()
        if existing_email:
            return {"message": "Email is already in use"}, 400
        user.email = email.strip()

    db.session.commit()

    return {
        "message": "Profile updated successfully",
        "user": {
            "id": user.id,
            "username": user.username,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "email": user.email,
            "role": user.role.name if user.role else None
        }
    }, 200
