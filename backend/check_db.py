import os
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
from dotenv import load_dotenv

load_dotenv()

database_url = os.getenv("DATABASE_URL")
print(f"Testing connection to: {database_url}")

if not database_url:
    print("Error: DATABASE_URL not found in environment variables.")
    exit(1)

try:
    engine = create_engine(database_url)
    connection = engine.connect()
    print("Successfully connected to the database!")
    connection.close()
except OperationalError as e:
    print("Failed to connect to the database.")
    print(f"Error details: {e}")
except Exception as e:
    print(f"An unexpected error occurred: {e}")
