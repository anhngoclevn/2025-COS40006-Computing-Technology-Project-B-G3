import sys
import os
from datetime import datetime
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from app.extensions import db
from app.models import User, Role

app = create_app()

with app.app_context():
    # init role
    admin_role = Role.query.filter_by(name="admin").first()
    if not admin_role:
        admin_role = Role(name="admin")
        db.session.add(admin_role)
        db.session.commit()
    supporter_role = Role.query.filter_by(name="supporter").first()
    if not supporter_role:
        supporter_role = Role(name="supporter")
        db.session.add(supporter_role)
        db.session.commit()
    print("✅ Roles created successfully.")    

    # init admin user
    if not User.query.filter_by(username="admin").first():
        admin = User(
            username="admin",
            first_name="System",
            last_name="Administrator",
            role_id=admin_role.id,
            is_active=True,
            must_change_password=True,
            created_by=None,
        )
        admin.set_password("admin123")  # hoặc config.DEFAULT_PASSWORD
        db.session.add(admin)
        db.session.commit()

    print("✅ Super Admin user created successfully.")
