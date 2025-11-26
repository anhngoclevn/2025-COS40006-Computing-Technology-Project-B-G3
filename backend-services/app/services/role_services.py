from app.models.role import Role
from flask import current_app
from app.extensions import db
from datetime import datetime

def get_all_roles():
    try:
        roles = Role.query.order_by(Role.name.asc()).all()

        role_list = []
        for role in roles:
            role_list.append({
                "id": role.id,
                "name": role.name,
            })

        return {
            "roles": role_list,
        }, 200

    except Exception as e:
        return {"error": str(e)}, 500
