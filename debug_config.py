import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from app.core.config import settings
print(f"POSTGRES_SERVER: {settings.POSTGRES_SERVER}")
print(f"POSTGRES_USER: {settings.POSTGRES_USER}")
print(f"POSTGRES_DB: {settings.POSTGRES_DB}")
print(f"SQLALCHEMY_DATABASE_URI: {settings.SQLALCHEMY_DATABASE_URI}")

from app.db.session import SessionLocal
from app.models.user import Role, User
print("Connecting to DB...")
db = SessionLocal()
try:
    print("Querying roles...")
    roles = db.query(Role).all()
    print(f"Roles found: {[r.name for r in roles]}")
except Exception as e:
    print(f"Error: {e}")
finally:
    db.close()
