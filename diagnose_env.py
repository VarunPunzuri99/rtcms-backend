import sys
import os

print(f"Python version: {sys.version}")
print(f"Python executable: {sys.executable}")
print(f"Current working directory: {os.getcwd()}")
print("\nSystem Path:")
for path in sys.path:
    print(f"  {path}")

try:
    import sqlalchemy
    print(f"\nSQLAlchemy found!")
    print(f"Location: {sqlalchemy.__file__}")
    print(f"Version: {sqlalchemy.__version__}")
except ImportError as e:
    print(f"\nImportError: {e}")
except Exception as e:
    print(f"\nError: {e}")
