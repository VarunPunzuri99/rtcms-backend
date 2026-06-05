import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from app.db.session import SessionLocal
from app.models.user import User

db = SessionLocal()
try:
    user = db.query(User).filter(User.email == "admin@rtcms.local").first()
    if user:
        user.email = "admin@rtcms.com"
        db.commit()
        print("✅ Success: Admin email updated to admin@rtcms.com")
    else:
        print("ℹ️ Info: admin@rtcms.local not found, it might already be fixed.")
finally:
    db.close()
