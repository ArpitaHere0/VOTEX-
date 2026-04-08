import psycopg2
from psycopg2 import pool
import os

# Database configuration (should ideally be in environment variables)
# Using the connection string provided in the requirements
DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://postgres:arpita@localhost:5432/VOTEX")

# Initialize a connection pool (min 1, max 10 connections)
try:
    db_pool = psycopg2.pool.SimpleConnectionPool(1, 10, DATABASE_URL)
    if db_pool:
        print("Database connection pool created successfully")
except Exception as e:
    print(f"Error connecting to database: {e}")
    db_pool = None

def get_db_connection():
    """Retrieve a connection from the pool."""
    if db_pool:
        return db_pool.getconn()
    else:
        # Fallback to direct connection if pool fails
        return psycopg2.connect(DATABASE_URL)

def release_db_connection(conn):
    """Release the connection back to the pool."""
    if db_pool and conn:
        db_pool.putconn(conn)
    elif conn:
        conn.close()

def init_db():
    # Schema initialization is now handled by reset_db.py
    pass

if __name__ != "__main__":
    # init_db() is intentionally disabled here to avoid schema conflicts.
    pass
