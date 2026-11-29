
import sqlite3
from pathlib import Path
import pytest
from services import sales_service


def test_record_multi_product_sale(tmp_path, monkeypatch):
    """A sale must save items, totals and inventory deductions."""

    db_path = tmp_path / "sales_test.db"

    schema_path = (
        Path(__file__).resolve().parents[1]
        / "database"
        / "schema.sql"
    )

    # Create a temporary database with sample products.
    with sqlite3.connect(db_path) as db:
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript(schema_path.read_text(encoding="utf-8"))

        db.execute(
            """
            INSERT INTO Product
            (product_id, sku, product_name, selling_price_cents)
            VALUES (1, 'NB001', 'Notebook', 400)
            """
        )

        db.execute(
            """
            INSERT INTO Product
            (product_id, sku, product_name, selling_price_cents)
            VALUES (2, 'PEN001', 'Pen', 150)
            """
        )

        db.execute(
            """
            INSERT INTO Inventory
            (product_id, quantity_on_hand)
            VALUES (1, 30), (2, 20)
            """
        )

    # Redirect the Sales Service to our temporary database.
    def test_connection():
        db = sqlite3.connect(db_path)
        db.execute("PRAGMA foreign_keys = ON")
        db.row_factory = sqlite3.Row
        return db

    monkeypatch.setattr(
        sales_service,
        "get_connection",
        test_connection,
    )

    # Record the customer's purchase.
    sale_id = sales_service.record_sale(
        sale_reference="SALE-001",
        items=[
            {"product_id": 1, "quantity": 3},
            {"product_id": 2, "quantity": 2},
        ],
    )

    # Verify the saved transaction.
    with test_connection() as db:
        sale = db.execute(
            "SELECT * FROM Sale WHERE sale_id = ?",
            (sale_id,),
        ).fetchone()

        sale_items = db.execute(
            """
            SELECT product_id, quantity, line_total_cents
            FROM SaleItem
            WHERE sale_id = ?
            ORDER BY product_id
            """,
            (sale_id,),
        ).fetchall()

        inventory = db.execute(
            """
            SELECT product_id, quantity_on_hand
            FROM Inventory
            ORDER BY product_id
            """
        ).fetchall()

        movements = db.execute(
            """
            SELECT product_id, movement_type, quantity_change
            FROM StockMovement
            ORDER BY product_id
            """
        ).fetchall()

        assert sale["sale_reference"] == "SALE-001"
        assert sale["total_amount_cents"] == 1500

        assert [
            (row["product_id"], row["quantity"], row["line_total_cents"])
            for row in sale_items
        ] == [(1, 3, 1200), (2, 2, 300)]

        assert [
            (row["product_id"], row["quantity_on_hand"])
            for row in inventory
        ] == [(1, 27), (2, 18)]

        assert [
            (row["product_id"], row["movement_type"],
             row["quantity_change"])
            for row in movements
        ] == [(1, "SALE", -3), (2, "SALE", -2)]


def test_insufficient_stock_rejects_entire_sale(tmp_path, monkeypatch):
    """An unavailable item must cause the entire sale to be rejected."""

    db_path = tmp_path / "insufficient_stock.db"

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
            (product_id, sku, product_name, selling_price_cents)
            VALUES
                (1, 'NB001', 'Notebook', 400),
                (2, 'PEN001', 'Pen', 150)
            """
        )

        db.execute(
            """
            INSERT INTO Inventory
            (product_id, quantity_on_hand)
            VALUES (1, 30), (2, 1)
            """
        )

    def test_connection():
        db = sqlite3.connect(db_path)
        db.execute("PRAGMA foreign_keys = ON")
        db.row_factory = sqlite3.Row
        return db

    monkeypatch.setattr(
        sales_service,
        "get_connection",
        test_connection,
    )

    # Request three notebooks and two pens.
    with pytest.raises(ValueError, match="Insufficient stock"):
        sales_service.record_sale(
            sale_reference="SALE-002",
            items=[
                {"product_id": 1, "quantity": 3},
                {"product_id": 2, "quantity": 2},
            ],
        )

    # Confirm that no partial transaction was saved.
    with test_connection() as db:
        sale_count = db.execute(
            "SELECT COUNT(*) FROM Sale"
        ).fetchone()[0]

        item_count = db.execute(
            "SELECT COUNT(*) FROM SaleItem"
        ).fetchone()[0]

        movement_count = db.execute(
            "SELECT COUNT(*) FROM StockMovement"
        ).fetchone()[0]

        inventory = db.execute(
            """
            SELECT product_id, quantity_on_hand
            FROM Inventory
            ORDER BY product_id
            """
        ).fetchall()

        assert sale_count == 0
        assert item_count == 0
        assert movement_count == 0

        assert [
            (row["product_id"], row["quantity_on_hand"])
            for row in inventory
        ] == [(1, 30), (2, 1)]


def test_duplicate_sale_reference_rejected(tmp_path, monkeypatch):
    """A duplicate reference must not create another sale."""

    db_path = tmp_path / "duplicate_sale.db"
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
            (product_id, sku, product_name, selling_price_cents)
            VALUES (1, 'NB001', 'Notebook', 400)
            """
        )

        db.execute(
            """
            INSERT INTO Inventory
            (product_id, quantity_on_hand)
            VALUES (1, 30)
            """
        )

    def test_connection():
        db = sqlite3.connect(db_path)
        db.execute("PRAGMA foreign_keys = ON")
        db.row_factory = sqlite3.Row
        return db

    monkeypatch.setattr(
        sales_service, "get_connection", test_connection
    )

    # The first sale succeeds.
    sales_service.record_sale(
        "SALE-001",
        [{"product_id": 1, "quantity": 3}],
    )

    # The duplicate sale reference must be rejected.
    with pytest.raises(sqlite3.IntegrityError):
        sales_service.record_sale(
            "SALE-001",
            [{"product_id": 1, "quantity": 2}],
        )

    with test_connection() as db:
        sale_count = db.execute(
            "SELECT COUNT(*) FROM Sale"
        ).fetchone()[0]

        quantity = db.execute(
            """
            SELECT quantity_on_hand
            FROM Inventory
            WHERE product_id = 1
            """
        ).fetchone()[0]

        movement_count = db.execute(
            "SELECT COUNT(*) FROM StockMovement"
        ).fetchone()[0]

        assert sale_count == 1
        assert quantity == 27
        assert movement_count == 1


@pytest.mark.parametrize(
    "reference, items",
    [
        ("", [{"product_id": 1, "quantity": 2}]),
        ("   ", [{"product_id": 1, "quantity": 2}]),
        ("SALE-004", []),
        ("SALE-004", "invalid items"),
        ("SALE-004", [{"product_id": 1, "quantity": 0}]),
        ("SALE-004", [{"product_id": 1, "quantity": -2}]),
        ("SALE-004", [{"product_id": 1, "quantity": 1.5}]),
        (
            "SALE-004",
            [
                {"product_id": 1, "quantity": 2},
                {"product_id": 1, "quantity": 3},
            ],
        ),
    ],
)
def test_invalid_sale_inputs_rejected(reference, items):
    """Reject invalid sales before accessing the database."""

    with pytest.raises(ValueError):
        sales_service.record_sale(
            sale_reference=reference,
            items=items,
        )

def test_sale_rolls_back_if_movement_fails(tmp_path, monkeypatch):
    """A failed movement must undo the entire multi-product sale."""

    db_path = tmp_path / "sale_rollback.db"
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
            (product_id, sku, product_name, selling_price_cents)
            VALUES
                (1, 'NB001', 'Notebook', 400),
                (2, 'PEN001', 'Pen', 150)
            """
        )

        db.execute(
            """
            INSERT INTO Inventory
            (product_id, quantity_on_hand)
            VALUES (1, 30), (2, 20)
            """
        )

        # Simulate failure only when saving the pen's sale movement.
        db.execute(
            """
            CREATE TRIGGER reject_pen_sale_movement
            BEFORE INSERT ON StockMovement
            WHEN NEW.product_id = 2
                 AND NEW.movement_type = 'SALE'
            BEGIN
                SELECT RAISE(ABORT, 'Simulated pen movement failure');
            END;
            """
        )

    def test_connection():
        db = sqlite3.connect(db_path)
        db.execute("PRAGMA foreign_keys = ON")
        db.row_factory = sqlite3.Row
        return db

    monkeypatch.setattr(
        sales_service,
        "get_connection",
        test_connection,
    )

    with pytest.raises(sqlite3.IntegrityError):
        sales_service.record_sale(
            sale_reference="SALE-ROLLBACK-001",
            items=[
                {"product_id": 1, "quantity": 3},
                {"product_id": 2, "quantity": 2},
            ],
        )

    # Confirm that no partial sale survived the failure.
    with test_connection() as db:
        sale_count = db.execute(
            "SELECT COUNT(*) FROM Sale"
        ).fetchone()[0]

        item_count = db.execute(
            "SELECT COUNT(*) FROM SaleItem"
        ).fetchone()[0]

        movement_count = db.execute(
            "SELECT COUNT(*) FROM StockMovement"
        ).fetchone()[0]

        inventory = db.execute(
            """
            SELECT product_id, quantity_on_hand
            FROM Inventory
            ORDER BY product_id
            """
        ).fetchall()

        assert sale_count == 0
        assert item_count == 0
        assert movement_count == 0

        assert [
            (row["product_id"], row["quantity_on_hand"])
            for row in inventory
        ] == [(1, 30), (2, 20)]
