import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from app.db.session import SessionLocal
from app.models.user import Role, User
db = SessionLocal()
try:
    roles = db.query(Role).all()
    users = db.query(User).all()
    print(f"Roles: {[r.name for r in roles]}")
    print(f"Users: {[u.email for u in users]}")
finally:
    db.close()
