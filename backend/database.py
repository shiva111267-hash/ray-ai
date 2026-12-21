
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "ray_ai.db")


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message TEXT NOT NULL,
                reply TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_id TEXT UNIQUE NOT NULL,
                filename TEXT NOT NULL,
                category TEXT NOT NULL,
                size_bytes INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_conversation(message, reply):
    with get_connection() as connection:
        connection.execute(
            "INSERT INTO conversations (message, reply) VALUES (?, ?)",
            (message, reply)
        )


def get_conversations(limit=50):
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM conversations ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()

        return [dict(row) for row in rows]


def save_file_metadata(file_id, filename, category, size_bytes):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO files
            (file_id, filename, category, size_bytes)
            VALUES (?, ?, ?, ?)
            """,
            (file_id, filename, category, size_bytes)
        )


def get_files(limit=100):
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM files ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()

        return [dict(row) for row in rows]


def delete_file_metadata(file_id):
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM files WHERE file_id = ?",
            (file_id,)
        )

        return cursor.rowcount > 0


def search_conversations(query, limit=100):
    query = query.strip()

    if not query:
        return []

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT * FROM conversations
            WHERE message LIKE ? OR reply LIKE ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (f"%{query}%", f"%{query}%", limit)
        ).fetchall()

        return [dict(row) for row in rows]
        

def get_memory_stats():
    with get_connection() as connection:

        conversation_count = connection.execute(
            "SELECT COUNT(*) FROM conversations"
        ).fetchone()[0]

        file_count = connection.execute(
            "SELECT COUNT(*) FROM files"
        ).fetchone()[0]

        return {
            "total_conversations": conversation_count,
            "total_files": file_count
        }
        
