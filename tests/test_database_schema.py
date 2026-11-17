
import sqlite3
from pathlib import Path

import pytest


SCHEMA_PATH = (
    Path(__file__).resolve().parents[1]
    / "database"
    / "schema.sql"
)


@pytest.fixture
def db():
    """Create a fresh temporary database for each test."""
    connection = sqlite3.connect(":memory:")
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(
        SCHEMA_PATH.read_text(encoding="utf-8")
    )

    yield connection

    connection.close()


def test_duplicate_sku_rejected(db):
    """Two products cannot share the same SKU."""
    db.execute(
        """
        INSERT INTO Product
        (sku, product_name, selling_price_cents)
        VALUES (?, ?, ?)
        """,
        ("NB001", "Notebook", 400),
    )

    with pytest.raises(sqlite3.IntegrityError):
        db.execute(
            """
            INSERT INTO Product
            (sku, product_name, selling_price_cents)
            VALUES (?, ?, ?)
            """,
            ("NB001", "Another Notebook", 500),
        )


def test_negative_price_rejected(db):
    """Products cannot have negative selling prices."""
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(
            """
            INSERT INTO Product
            (sku, product_name, selling_price_cents)
            VALUES (?, ?, ?)
            """,
            ("PEN001", "Pen", -150),
        )


def test_negative_inventory_rejected(db):
    """Available inventory cannot be negative."""
    db.execute(
        """
        INSERT INTO Product
        (sku, product_name, selling_price_cents)
        VALUES (?, ?, ?)
        """,
        ("NB001", "Notebook", 400),
    )

    product_id = db.execute(
        "SELECT product_id FROM Product WHERE sku = ?",
        ("NB001",),
    ).fetchone()[0]

    with pytest.raises(sqlite3.IntegrityError):
        db.execute(
            """
            INSERT INTO Inventory
            (product_id, quantity_on_hand)
            VALUES (?, ?)
            """,
            (product_id, -5),
        )


def test_inventory_requires_existing_product(db):
    """Inventory cannot reference a nonexistent product."""
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(
            """
            INSERT INTO Inventory
            (product_id, quantity_on_hand)
            VALUES (?, ?)
            """,
            (9999, 10),
        )
