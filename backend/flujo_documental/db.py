import mysql.connector
from flask import current_app


def get_connection():
    return mysql.connector.connect(**current_app.config["DB_CONFIG"])