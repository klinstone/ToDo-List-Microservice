import psycopg2
from psycopg2.extras import RealDictCursor
import os

DB_HOST = os.getenv("POSTGRES_HOST", "localhost")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")
DB_NAME = os.getenv("POSTGRES_DB", "todo_db")
DB_USER = os.getenv("POSTGRES_USER", "todo_user")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "todo_password")


def get_db_connection():
    """Создания подключения к базе данных"""
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        cursor_factory=RealDictCursor
    )
    return conn


def init_db():
    """Создания таблицы при старте приложения"""
    conn = get_db_connection()
    cursor = conn.cursor()

    create_table_query = """
        CREATE TABLE IF NOT EXISTS tasks(
             id SERIAL PRIMARY KEY,
             title VARCHAR(255) NOT NULL,
             is_done BOOLEAN DEFAULT FALSE
     );
    """

    cursor.execute(create_table_query)
    conn.commit()
    cursor.close()
    conn.close()