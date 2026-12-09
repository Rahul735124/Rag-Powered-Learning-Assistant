
import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from contextlib import contextmanager
import json


# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Database directory and file
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DATA_DIR / "documents.db"


@contextmanager
def get_connection():
    """Open the SQLite database and close it after use."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database():
    """Create the documents table and add any missing columns."""

    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                document_id TEXT PRIMARY KEY,
                student_id TEXT,
                title TEXT NOT NULL,
                author TEXT,
                subject TEXT,
                description TEXT,
                filename TEXT NOT NULL,
                file_type TEXT NOT NULL,
                file_path TEXT NOT NULL,
                total_pages INTEGER,
                total_chunks INTEGER NOT NULL,
                uploaded_at TEXT NOT NULL,
                word_count INTEGER,
                character_count INTEGER,
                headings TEXT
            )
        """)

        # This migration also supports an older documents table.
        existing_columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(documents)"
            ).fetchall()
        }

        new_columns = {
            "student_id": "TEXT",
            "title": "TEXT",
            "author": "TEXT",
            "subject": "TEXT",
            "description": "TEXT",
            "total_pages": "INTEGER",
            "word_count": "INTEGER",
            "character_count": "INTEGER",
            "headings": "TEXT"
        }

        for column_name, column_type in new_columns.items():
            if column_name not in existing_columns:
                connection.execute(
                    f"ALTER TABLE documents ADD COLUMN {column_name} {column_type}"
                )

        # Give older records a title based on their filename.
        connection.execute("""
            UPDATE documents
            SET title = filename
            WHERE title IS NULL OR title = ''
        """)



def save_document_metadata(
    document_id: str,
    filename: str,
    file_type: str,
    file_path: str,
    total_chunks: int,
    title: str | None = None,
    author: str | None = None,
    subject: str | None = None,
    description: str | None = None,
    student_id: str | None = None,
    total_pages: int | None = None,
    word_count: int | None = None,
    character_count: int | None = None,
    headings: list[str] | None = None
):
    """Save complete document information."""

    uploaded_at = datetime.now(timezone.utc).isoformat()

    document_title = title or Path(filename).stem

    headings_json = json.dumps(headings or [])

    with get_connection() as connection:
        connection.execute("""
            INSERT INTO documents (
                document_id,
                student_id,
                title,
                author,
                subject,
                description,
                filename,
                file_type,
                file_path,
                total_pages,
                total_chunks,
                uploaded_at,
                word_count,
                character_count,
                headings
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            document_id,
            student_id,
            document_title,
            author,
            subject,
            description,
            filename,
            file_type,
            file_path,
            total_pages,
            total_chunks,
            uploaded_at,
            word_count,
            character_count,
            headings_json
        ))
def format_document_metadata(document):
    """Convert stored JSON headings into a Python list."""

    if not document:
        return None

    document = dict(document)

    try:
        document["headings"] = json.loads(
            document.get("headings") or "[]"
        )
    except (json.JSONDecodeError, TypeError):
        document["headings"] = []

    return document

def get_all_documents():
    """Get document information without exposing local file paths."""

    with get_connection() as connection:
        rows = connection.execute("""
            SELECT
                document_id,
                student_id,
                title,
                author,
                subject,
                description,
                filename,
                file_type,
                total_pages,
                total_chunks,
                uploaded_at,
                word_count,
                character_count,
                headings
            FROM documents
            ORDER BY uploaded_at DESC
        """).fetchall()

    return [
        format_document_metadata(row)
        for row in rows
    ]


def get_document_by_id(document_id: str):
    """Get one document, including its file path for internal operations."""

    with get_connection() as connection:
        row = connection.execute("""
            SELECT *
            FROM documents
            WHERE document_id = ?
        """, (document_id,)).fetchone()

    return format_document_metadata(row)


def delete_document_metadata(document_id: str):
    """Delete a document's database record."""

    with get_connection() as connection:
        connection.execute("""
            DELETE FROM documents
            WHERE document_id = ?
        """, (document_id,))


# Initialize the database when this module is imported.
initialize_database()
