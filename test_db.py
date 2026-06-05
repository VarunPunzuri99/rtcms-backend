import sys
import os
sys.path.insert(0, os.path.dirname(__file__))
from app.db.session import SessionLocal
from sqlalchemy import text

db = SessionLocal()
try:
    result = db.execute(text("SELECT 1")).fetchone()
    print(f"✅ Connection successful: {result}")
except Exception as e:
    print(f"❌ Connection failed: {e}")
finally:
    db.close()
