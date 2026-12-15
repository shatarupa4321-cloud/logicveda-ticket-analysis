import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")
    database = os.getenv("DB_NAME")

    if not user or not password or not database:
        raise ValueError("Database credentials are missing")

    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=user,
        password=password,
        database=database
    )