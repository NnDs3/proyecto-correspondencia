import os
import mysql.connector


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "flujo"),
        password=os.getenv("DB_PASSWORD", "flujo123"),
        database=os.getenv("DB_NAME", "correspondencia_db"),
    )