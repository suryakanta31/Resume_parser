from database import engine
from sqlalchemy import text

def add_quality_score_column():
    with engine.connect() as conn:
        conn.execution_options(isolation_level="AUTOCOMMIT")
        
        try:
            print("Attempting to add resume_quality_score column...")
            # SQLite syntax (assuming SQLite based on file list having resume_parser.db, though user mentioned MySQL in full stack request, the file list shows resume_parser.db. 
            # safe to use ADD COLUMN which works in both for simple types)
            sql = "ALTER TABLE candidates ADD COLUMN resume_quality_score INTEGER;"
            conn.execute(text(sql))
            print("Success: Added resume_quality_score")
        except Exception as e:
            if "duplicate column" in str(e).lower() or "exists" in str(e).lower():
                print("Column already exists.")
            else:
                print(f"Error adding column: {e}")

if __name__ == "__main__":
    print("Starting migration...")
    add_quality_score_column()
    print("Migration complete.")
