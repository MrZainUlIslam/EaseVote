import mysql.connector
import os

# Read DB credentials from environment variables (Render will set these)
DB_HOST = os.getenv("DB_HOST", "sql12.freesqldatabase.com")
DB_NAME = os.getenv("DB_NAME", "sql12807970")
DB_USER = os.getenv("DB_USER", "sql12807970")
DB_PASS = os.getenv("DB_PASS", "aDTNJuAqm1")
DB_PORT = int(os.getenv("DB_PORT", 3306))

def get_connection():
    return mysql.connector.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
        port=DB_PORT
    )
