from database import engine, Base
import models
from sqlalchemy import text

def reset_database():
    print("Resetting database...")
    try:
        # Drop all tables
        # reflect=True is not strictly necessary if we rely on metadata for drop_all
        # but let's try strict drop_all
        Base.metadata.drop_all(bind=engine)
        print("Dropped all tables.")
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        print("Created all tables with new schema.")
        
    except Exception as e:
        print(f"Error resetting database: {e}")

if __name__ == "__main__":
    reset_database()
