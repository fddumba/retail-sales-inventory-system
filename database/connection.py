
import sqlite3
from pathlib import Path


# Locate the database folder regardless of where Python is launched.
DATABASE_DIR = Path(__file__).resolve().parent

# Persistent database file (excluded from GitHub).
DATABASE_PATH = DATABASE_DIR / "retail_store.db"

# SQL blueprint for creating our five tables.
SCHEMA_PATH = DATABASE_DIR / "schema.sql"


def get_connection():
    """Open the database and enable referential integrity."""
    connection = sqlite3.connect(DATABASE_PATH)

    # SQLite requires this setting for each new connection.
    connection.execute("PRAGMA foreign_keys = ON")

    # Return rows that can be accessed by column name.
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():
    """Create the database tables if they do not already exist."""
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    with get_connection() as connection:
        schema = SCHEMA_PATH.read_text(encoding="utf-8")
        connection.executescript(schema)


if __name__ == "__main__":
    initialize_database()
    print("Database initialized successfully.")
    print(f"Database location: {DATABASE_PATH}")
