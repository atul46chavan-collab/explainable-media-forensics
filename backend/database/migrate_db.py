from sqlalchemy import text
from db import engine

def migrate():
    with engine.connect() as conn:
        print("Migrating database...")
        try:
            conn.execute(text("ALTER TABLE analysis_reports ADD COLUMN media_type VARCHAR(50) DEFAULT 'image'"))
            print("Added media_type column")
        except Exception as e:
            print(f"Column media_type might already exist: {e}")
            
        try:
            conn.execute(text("ALTER TABLE analysis_reports ADD COLUMN video_metadata JSONB"))
            print("Added video_metadata column")
        except Exception as e:
            print(f"Column video_metadata might already exist: {e}")
            
        try:
            conn.execute(text("ALTER TABLE analysis_reports ADD COLUMN timestamps JSONB"))
            print("Added timestamps column")
        except Exception as e:
            print(f"Column timestamps might already exist: {e}")
        
        conn.commit()
        print("Migration complete.")

if __name__ == "__main__":
    migrate()
