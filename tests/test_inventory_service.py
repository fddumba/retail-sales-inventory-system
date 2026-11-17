
import sqlite3
from pathlib import Path
import pytest
from services import inventory_service


def test_record_opening_stock(tmp_path, monkeypatch):
    """Opening stock must update inventory and record a movement."""

    db_path = tmp_path / "test_inventory.db"

    schema_path = (
        Path(__file__).resolve().parents[1]
        / "database"
        / "schema.sql"
    )

    # Create the temporary database.
    with sqlite3.connect(db_path) as db:
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript(schema_path.read_text(encoding="utf-8"))

        # Register a sample notebook.
        db.execute(
            """
            INSERT INTO Product
            (sku, product_name, selling_price_cents)
            VALUES (?, ?, ?)
            """,
            ("NB001", "Notebook", 400),
        )

        db.execute(
            """
            INSERT INTO Inventory
            (product_id, quantity_on_hand)
            VALUES (?, ?)
            """,
            (1, 0),
        )

    # Redirect the service to our temporary database.
    def test_connection():
        db = sqlite3.connect(db_path)
        db.execute("PRAGMA foreign_keys = ON")
        db.row_factory = sqlite3.Row
        return db

    monkeypatch.setattr(
        inventory_service,
        "get_connection",
        test_connection,
    )

    # Record opening stock.
    result = inventory_service.record_opening_stock(
        product_id=1,
        quantity=30,
    )

    assert result == 30

    # Verify the inventory balance.
    with test_connection() as db:
        inventory = db.execute(
            """
            SELECT quantity_on_hand
            FROM Inventory
            WHERE product_id = ?
            """,
            (1,),
        ).fetchone()

        movement = db.execute(
            """
            SELECT movement_type, quantity_change
            FROM StockMovement
            WHERE product_id = ?
            """,
            (1,),
        ).fetchone()

        assert inventory["quantity_on_hand"] == 30
        assert movement["movement_type"] == "OPENING"
        assert movement["quantity_change"] == 30

import pytest


def test_opening_stock_cannot_be_recorded_twice(tmp_path, monkeypatch):
    """A second opening stock entry must be rejected."""

    db_path = tmp_path / "test_duplicate_opening.db"

    schema_path = (
        Path(__file__).resolve().parents[1]
        / "database"
        / "schema.sql"
    )

    with sqlite3.connect(db_path) as db:
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript(schema_path.read_text(encoding="utf-8"))

        db.execute(
            """
            INSERT INTO Product
            (sku, product_name, selling_price_cents)
            VALUES (?, ?, ?)
            """,
            ("NB001", "Notebook", 400),
        )

        db.execute(
            """
            INSERT INTO Inventory
            (product_id, quantity_on_hand)
            VALUES (?, ?)
            """,
            (1, 0),
        )

    def test_connection():
        db = sqlite3.connect(db_path)
        db.execute("PRAGMA foreign_keys = ON")
        db.row_factory = sqlite3.Row
        return db

    monkeypatch.setattr(
        inventory_service,
        "get_connection",
        test_connection,
    )

    # First opening stock entry succeeds.
    inventory_service.record_opening_stock(1, 30)

    # Second opening stock entry must fail.
    with pytest.raises(ValueError):
        inventory_service.record_opening_stock(1, 20)

    # Verify that stock and movement history remain unchanged.
    with test_connection() as db:
        quantity = db.execute(
            """
            SELECT quantity_on_hand
            FROM Inventory
            WHERE product_id = 1
            """
        ).fetchone()[0]

        movements = db.execute(
            """
            SELECT COUNT(*)
            FROM StockMovement
            WHERE product_id = 1
            """
        ).fetchone()[0]

        assert quantity == 30
        assert movements == 1

def test_opening_stock_rolls_back_if_movement_fails(
    tmp_path, monkeypatch
):
    """A failed movement insertion must undo the stock update."""

    db_path = tmp_path / "rollback_inventory.db"

    schema_path = (
        Path(__file__).resolve().parents[1]
        / "database"
        / "schema.sql"
    )

    with sqlite3.connect(db_path) as db:
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript(schema_path.read_text(encoding="utf-8"))

        db.execute(
            """
            INSERT INTO Product
            (sku, product_name, selling_price_cents)
            VALUES (?, ?, ?)
            """,
            ("NB001", "Notebook", 400),
        )

        db.execute(
            """
            INSERT INTO Inventory
            (product_id, quantity_on_hand)
            VALUES (?, ?)
            """,
            (1, 0),
        )

        # Simulate a failure when recording a stock movement.
        db.execute(
            """
            CREATE TRIGGER reject_stock_movement
            BEFORE INSERT ON StockMovement
            BEGIN
                SELECT RAISE(ABORT, 'Simulated movement failure');
            END;
            """
        )

    def test_connection():
        db = sqlite3.connect(db_path)
        db.execute("PRAGMA foreign_keys = ON")
        db.row_factory = sqlite3.Row
        return db

    monkeypatch.setattr(
        inventory_service,
        "get_connection",
        test_connection,
    )

    with pytest.raises(sqlite3.IntegrityError):
        inventory_service.record_opening_stock(1, 30)

    # Verify that no partial inventory update remains.
    with test_connection() as db:
        quantity = db.execute(
            """
            SELECT quantity_on_hand
            FROM Inventory
            WHERE product_id = 1
            """
        ).fetchone()[0]

        movements = db.execute(
            """
            SELECT COUNT(*)
            FROM StockMovement
            WHERE product_id = 1
            """
        ).fetchone()[0]

        assert quantity == 0
        assert movements == 0

def test_stock_receipts_increase_inventory(tmp_path, monkeypatch):
    """Repeated receipts must increase stock and preserve movement history."""

    db_path = tmp_path / "receipts_test.db"

    schema_path = (
        Path(__file__).resolve().parents[1]
        / "database"
        / "schema.sql"
    )

    with sqlite3.connect(db_path) as db:
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript(schema_path.read_text(encoding="utf-8"))

        db.execute(
            """
            INSERT INTO Product
            (sku, product_name, selling_price_cents)
            VALUES (?, ?, ?)
            """,
            ("NB001", "Notebook", 400),
        )

        db.execute(
            """
            INSERT INTO Inventory
            (product_id, quantity_on_hand)
            VALUES (?, ?)
            """,
            (1, 0),
        )

    def test_connection():
        db = sqlite3.connect(db_path)
        db.execute("PRAGMA foreign_keys = ON")
        db.row_factory = sqlite3.Row
        return db

    monkeypatch.setattr(
        inventory_service,
        "get_connection",
        test_connection,
    )

    # Establish opening stock.
    inventory_service.record_opening_stock(1, 30)

    # Record two additional deliveries.
    first_balance = inventory_service.record_stock_receipt(
        product_id=1,
        quantity=10,
        note="First supplier delivery",
    )

    second_balance = inventory_service.record_stock_receipt(
        product_id=1,
        quantity=15,
        note="Second supplier delivery",
    )

    assert first_balance == 40
    assert second_balance == 55

    with test_connection() as db:
        inventory = db.execute(
            """
            SELECT quantity_on_hand
            FROM Inventory
            WHERE product_id = 1
            """
        ).fetchone()

        movements = db.execute(
            """
            SELECT movement_type, quantity_change
            FROM StockMovement
            WHERE product_id = 1
            ORDER BY movement_id
            """
        ).fetchall()

        assert inventory["quantity_on_hand"] == 55

        assert [
            (row["movement_type"], row["quantity_change"])
            for row in movements
        ] == [
            ("OPENING", 30),
            ("RECEIPT", 10),
            ("RECEIPT", 15),
        ]

@pytest.mark.parametrize(
    "product_id, quantity",
    [
        (1, 0),
        (1, -5),
        (1, 2.5),
        (0, 10),
        (-1, 10),
        ("1", 10),
    ],
)
def test_invalid_stock_receipts_rejected(product_id, quantity):
    """Invalid stock receipt inputs must be rejected."""

    with pytest.raises(ValueError):
        inventory_service.record_stock_receipt(
            product_id=product_id,
            quantity=quantity,
        )

def test_stock_receipt_rolls_back_if_movement_fails(
    tmp_path, monkeypatch
):
    """A failed receipt movement must undo the inventory increase."""

    db_path = tmp_path / "receipt_rollback.db"

    schema_path = (
        Path(__file__).resolve().parents[1]
        / "database"
        / "schema.sql"
    )

    with sqlite3.connect(db_path) as db:
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript(schema_path.read_text(encoding="utf-8"))

        db.execute(
            """
            INSERT INTO Product
            (sku, product_name, selling_price_cents)
            VALUES (?, ?, ?)
            """,
            ("NB001", "Notebook", 400),
        )

        db.execute(
            """
            INSERT INTO Inventory
            (product_id, quantity_on_hand)
            VALUES (?, ?)
            """,
            (1, 0),
        )

        db.execute(
            """
            INSERT INTO StockMovement
            (product_id, movement_type, quantity_change, note)
            VALUES (?, 'OPENING', ?, ?)
            """,
            (1, 30, "Initial stock"),
        )

        db.execute(
            """
            UPDATE Inventory
            SET quantity_on_hand = 30
            WHERE product_id = 1
            """
        )

        # Deliberately reject new receipt movement records.
        db.execute(
            """
            CREATE TRIGGER reject_receipt_movement
            BEFORE INSERT ON StockMovement
            WHEN NEW.movement_type = 'RECEIPT'
            BEGIN
                SELECT RAISE(ABORT, 'Simulated receipt failure');
            END;
            """
        )

    def test_connection():
        db = sqlite3.connect(db_path)
        db.execute("PRAGMA foreign_keys = ON")
        db.row_factory = sqlite3.Row
        return db

    monkeypatch.setattr(
        inventory_service,
        "get_connection",
        test_connection,
    )

    # Attempt to receive 10 additional units.
    with pytest.raises(sqlite3.IntegrityError):
        inventory_service.record_stock_receipt(
            product_id=1,
            quantity=10,
            note="Supplier delivery",
        )

    # Verify stock did not increase after the failed movement.
    with test_connection() as db:
        quantity = db.execute(
            """
            SELECT quantity_on_hand
            FROM Inventory
            WHERE product_id = 1
            """
        ).fetchone()[0]

        movements = db.execute(
            """
            SELECT movement_type, quantity_change
            FROM StockMovement
            WHERE product_id = 1
            ORDER BY movement_id
            """
        ).fetchall()

        assert quantity == 30
        assert len(movements) == 1
        assert movements[0]["movement_type"] == "OPENING"
        assert movements[0]["quantity_change"] == 30
