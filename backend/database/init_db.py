import sys
import os

# Add root and database folders to path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DB_DIR = os.path.join(ROOT_DIR, "backend", "database")
sys.path.append(ROOT_DIR)
sys.path.append(DB_DIR)

from db import engine, Base
from models import AnalysisReport

def init_db():
    print("🚀 Re-initializing PostgreSQL Database (testDB)...")
    try:
        # Drop and recreate for schema consistency
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)
        print("✅ Tables created successfully.")
    except Exception as e:
        print(f"❌ Initialization failed: {e}")

if __name__ == "__main__":
    init_db()
