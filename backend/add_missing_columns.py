from database import engine
from sqlalchemy import text

def add_columns():
    with engine.connect() as conn:
        conn.execution_options(isolation_level="AUTOCOMMIT")
        
        # Columns to check and add
        # Syntax: (column_name, column_type)
        columns = [
            ("parsing_status", "VARCHAR DEFAULT 'pending'"),
            ("parsing_confidence", "FLOAT"),
            ("parsing_time_ms", "INTEGER"),
            ("parsed_data", "JSONB"),
            # Personal Info
            ("full_name", "VARCHAR"),
            ("email", "VARCHAR"),
            ("phone", "VARCHAR"),
            ("location_city", "VARCHAR"),
            ("location_state", "VARCHAR"),
            ("location_country", "VARCHAR"),
            ("linkedin_url", "VARCHAR"),
            ("github_url", "VARCHAR"),
            ("portfolio_url", "VARCHAR"),
            # Professional Info
            ("total_experience_years", "FLOAT"),
            ("current_job_title", "VARCHAR"),
            ("current_company", "VARCHAR"),
            # Timestamps
            ("created_at", "TIMESTAMP WITH TIME ZONE DEFAULT NOW()"),
            ("updated_at", "TIMESTAMP WITH TIME ZONE")
        ]
        
        for col_name, col_type in columns:
            try:
                print(f"Attempting to add {col_name}...")
                # Postgres "ADD COLUMN IF NOT EXISTS" is standard
                sql = f"ALTER TABLE candidates ADD COLUMN IF NOT EXISTS {col_name} {col_type};"
                conn.execute(text(sql))
                print(f"Success: Added/Verified {col_name}")
            except Exception as e:
                print(f"Error adding {col_name}: {e}")

if __name__ == "__main__":
    print("Starting schema migration...")
    add_columns()
    print("Migration complete.")
