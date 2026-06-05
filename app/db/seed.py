"""
RTCMS Database Seed Script
Run this ONCE after initial migration to create the 4 default roles and admin user.
Usage: python -m app.db.seed
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from app.db.session import SessionLocal
from app.models.user import User, Role
from app.core.security import get_password_hash

ROLES = [
    {
        "name": "ADMIN",
        "permissions": [
            "user:create", "user:read", "user:update", "user:delete",
            "role:assign", "client:all", "task:all", "template:all",
            "workflow:override", "analytics:global"
        ]
    },
    {
        "name": "MANAGER",
        "permissions": [
            "client:create", "client:edit", "client:read",
            "template:create", "template:edit", "template:read",
            "task:assign", "task:reassign", "task:read",
            "report:team"
        ]
    },
    {
        "name": "CREATOR",
        "permissions": [
            "task:read_assigned", "task:update_progress",
            "task:upload_files", "task:submit_review"
        ]
    },
    {
        "name": "REVIEWER",
        "permissions": [
            "task:review_inbox", "task:review_submitted",
            "task:approve", "task:reject", "task:add_feedback"
        ]
    },
]

ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@rtcms.com")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "Admin@1234")
ADMIN_NAME = "System Administrator"


def seed():
    db = SessionLocal()
    try:
        print("🌱 Seeding RTCMS database...")

        # Create roles
        role_objects = {}
        for role_data in ROLES:
            existing = db.query(Role).filter(Role.name == role_data["name"]).first()
            if existing:
                print(f"  ✅ Role '{role_data['name']}' already exists, skipping.")
                role_objects[role_data["name"]] = existing
            else:
                role = Role(
                    name=role_data["name"],
                    permissions=str(role_data["permissions"])  # stored as string repr
                )
                db.add(role)
                db.flush()
                role_objects[role_data["name"]] = role
                print(f"  ✅ Created role: {role_data['name']}")

        # Create admin user
        existing_admin = db.query(User).filter(User.email == ADMIN_EMAIL).first()
        if existing_admin:
            print(f"  ✅ Admin user '{ADMIN_EMAIL}' already exists, skipping.")
        else:
            admin_user = User(
                email=ADMIN_EMAIL,
                hashed_password=get_password_hash(ADMIN_PASSWORD),
                full_name=ADMIN_NAME,
                is_active=True,
            )
            # Assign ADMIN role
            admin_user.roles.append(role_objects["ADMIN"])
            db.add(admin_user)
            print(f"  ✅ Created admin user: {ADMIN_EMAIL}")

        db.commit()
        print("\n🚀 Seeding complete!")
        print(f"   Admin Email:    {ADMIN_EMAIL}")
        print(f"   Admin Password: {ADMIN_PASSWORD}")
        print(f"   Login at:       http://localhost:8000/docs")

    except Exception as e:
        db.rollback()
        print(f"❌ Seeding failed: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
