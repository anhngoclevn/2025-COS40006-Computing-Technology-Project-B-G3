from app.models.user import User
from app.models.role import Role
from flask import current_app
from app.extensions import db
from datetime import datetime

def get_users(current_user_id, search=None, page=1, page_size=10):
    try:
        query = User.query.filter(User.id != current_user_id)

        if search:
            search_pattern = f"%{search}%"
            query = query.filter(User.username.ilike(search_pattern))

        total = query.count()
        users = query.order_by(User.username.asc()) \
                     .paginate(page=page, per_page=page_size, error_out=False).items

        user_list = []
        for user in users:
            user_list.append({
                "id": user.id,
                "username": user.username,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "role": user.role.name if user.role else None,
                "email": user.email,
                "role_id": user.role_id,
                "is_active": user.is_active,
                "created_at": user.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                "creator": user.creator.username if user.creator else None
            })

        return {
            "users": user_list,
            "total": total,
            "page": page,
            "page_size": page_size
        }, 200

    except Exception as e:
        return {"error": str(e)}, 500


def get_avaliable_users(current_user_id):
    try:
        user_list = User.query.filter(
            User.id != current_user_id,
            User.is_active == True
        ).all()

        return {
            "users": [
                {
                    "id": user.id,
                    "username": user.username,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "role": user.role.name if user.role else None,
                    "email": user.email,
                    "role_id": user.role_id,
                }
                for user in user_list
            ]
        }, 200
    except Exception as e:
        return {"error": str(e)}, 500


def create_new_user(username, first_name, last_name, role_id, created_by, email):
    if not username or not username.strip():
        return {"message": "Username is required"}, 400
    if not first_name or not first_name.strip():
        return {"message": "First name is required"}, 400
    if not last_name or not last_name.strip():
        return {"message": "Last name is required"}, 400
    if not role_id:
        return {"message": "Role ID is required"}, 400
    
    existing_user = User.query.filter_by(username=username).first()
    if existing_user:
        return {"message": "User already exists"}, 400

    new_user = User(
        username=username,
        first_name=first_name,
        last_name=last_name,
        role_id=role_id,
        email=email,
        created_by=created_by,
        must_change_password=True,
        is_active=True,
        created_at=datetime.utcnow()
    )
    new_user.set_password(current_app.config["DEFAULT_PASSWORD"])

    db.session.add(new_user)
    db.session.commit()

    return {
        "message": "User created successfully",
        "user": {
            "id": new_user.id,
            "username": new_user.username,
            "first_name": new_user.first_name,
            "last_name": new_user.last_name,
            "role": new_user.role.name if new_user.role else None,
            "email": new_user.email,
            "role_id": new_user.role_id,
        }
    }, 201


def lock_user(user_id):
    try:
        if not user_id:
            return {"message": "User ID is required"}, 400

        user = User.query.filter_by(id=user_id).first()
        if not user:
            return {"message": "User not found"}, 404
        if not user.is_active:
            return {"message": "User is already locked"}, 400

        user.is_active = False
        db.session.commit()

        return {"message": f"User '{user.username}' has been locked successfully"}, 200

    except Exception as e:
        db.session.rollback()
        return {"error": str(e)}, 500


def unlock_user(user_id):
    try:
        if not user_id:
            return {"message": "User ID is required"}, 400

        user = User.query.filter_by(id=user_id).first()
        if not user:
            return {"message": "User not found"}, 404
        if user.is_active:
            return {"message": "User is already unlocked"}, 400

        user.is_active = True
        db.session.commit()

        return {"message": f"User '{user.username}' has been unlocked successfully"}, 200

    except Exception as e:
        db.session.rollback()
        return {"error": str(e)}, 500


def bulk_lock_users(user_ids):
    if not isinstance(user_ids, list) or not user_ids:
        return {"error": "user_ids must be a non-empty list"}, 400

    results = []
    for uid in user_ids:
        response, status = lock_user(uid)
        results.append({
            "user_id": uid,
            "status": status,
            "message": response.get("message", "")
        })

    return {"results": results}, 200


def bulk_unlock_users(user_ids):
    if not isinstance(user_ids, list) or not user_ids:
        return {"error": "user_ids must be a non-empty list"}, 400

    results = []
    for uid in user_ids:
        response, status = unlock_user(uid)
        results.append({
            "user_id": uid,
            "status": status,
            "message": response.get("message", "")
        })

    return {"results": results}, 200


def reset_password(user_id):
    try:
        if not user_id:
            return {"message": "User ID is required"}, 400

        user = User.query.filter_by(id=user_id).first()
        if not user:
            return {"message": "User not found"}, 404

        default_password = current_app.config.get("DEFAULT_PASSWORD")
        if not default_password:
            return {"message": "Default password not configured"}, 500

        user.set_password(default_password)
        user.must_change_password = True
        db.session.commit()

        return {"message": f"Password for user '{user.username}' has been reset successfully"}, 200

    except Exception as e:
        db.session.rollback()
        return {"error": str(e)}, 500


def bulk_reset_passwords(user_ids):
    if not isinstance(user_ids, list) or not user_ids:
        return {"error": "user_ids must be a non-empty list"}, 400

    default_password = current_app.config.get("DEFAULT_PASSWORD")
    if not default_password:
        return {"message": "Default password not configured"}, 500

    results = []
    try:
        for uid in user_ids:
            user = User.query.filter_by(id=uid).first()

            if not user:
                results.append({
                    "user_id": uid,
                    "status": 404,
                    "message": "User not found"
                })
                continue

            user.set_password(default_password)
            user.must_change_password = True
            results.append({
                "user_id": uid,
                "status": 200,
                "message": f"Password reset for '{user.username}'"
            })

        db.session.commit()
        return {"results": results}, 200

    except Exception as e:
        db.session.rollback()
        return {"error": str(e)}, 500


def delete_user(user_id):
    try:
        user = User.query.filter_by(id=user_id).first()
        if not user:
            return {"message": "User not found"}, 404

        if user.role and user.role.name.lower() == "admin":
            admin_count = User.query \
                .join(Role) \
                .filter(Role.name == "admin", User.id != user_id) \
                .count()
            if admin_count == 0:
                return {"message": "Cannot delete the last admin user"}, 400

        db.session.delete(user)
        db.session.commit()

        return {"message": f"User '{user.username}' deleted successfully"}, 200

    except Exception as e:
        db.session.rollback()
        return {"error": str(e)}, 500


def bulk_delete_users(user_ids):
    if not isinstance(user_ids, list) or not user_ids:
        return {"error": "user_ids must be a non-empty list"}, 400

    try:
        users_to_delete = User.query.filter(User.id.in_(user_ids)).all()
        existing_user_ids = {user.id for user in users_to_delete}

        results = []
        for uid in user_ids:
            if uid not in existing_user_ids:
                results.append({
                    "user_id": uid,
                    "status": 404,
                    "message": "User not found"
                })
                continue

            user = next(u for u in users_to_delete if u.id == uid)

            if user.role and user.role.name.lower() == "admin":
                other_admins = User.query \
                    .join(Role) \
                    .filter(Role.name == "admin", User.id != user.id) \
                    .count()
                if other_admins == 0:
                    return {
                        "error": f"Cannot delete the last admin user (username='{user.username}')"
                    }, 400

        for user in users_to_delete:
            db.session.delete(user)
            results.append({
                "user_id": user.id,
                "status": 200,
                "message": f"User '{user.username}' deleted successfully"
            })

        db.session.commit()
        return {"results": results}, 200

    except Exception as e:
        db.session.rollback()
        return {"error": str(e)}, 500


def update_user_info(user_id, username, first_name, last_name, role_id, email):
    try:
        user = User.query.filter_by(id=user_id).first()
        if not user:
            return {"message": "User not found."}, 404

        user.username = username
        user.first_name = first_name
        user.last_name = last_name
        user.role_id = role_id
        user.email = email

        db.session.commit()

        return {
            "message": "User updated successfully.",
            "user": {
                "id": user.id,
                "username": user.username,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "role_id": user.role_id,
                "role": user.role.name if user.role else None,
                "email": user.email,
            }
        }, 200
    except Exception as e:
        db.session.rollback()
        return {"message": str(e)}, 500