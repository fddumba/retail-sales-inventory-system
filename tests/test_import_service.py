
import sqlite3

from services import import_service
"""Automated tests for CSV sales import validation."""

import pytest

from services.import_service import (
    validate_csv_structure,
    validate_csv_rows,
    group_sales_transactions,
    parse_csv_for_preview,
)


HEADER = "sale_reference,sale_datetime,sku,quantity,unit_price"


def test_valid_csv_structure():
    assert validate_csv_structure(HEADER) is True


def test_missing_csv_columns_rejected():
    with pytest.raises(ValueError, match="Missing required CSV columns"):
        validate_csv_structure("sale_reference,sku,quantity")


def test_valid_operational_csv_row():
    csv_text = (
        HEADER + "\n"
        "SALE-A,2026-12-07 10:00:00,NB001,2,"
    )

    records = validate_csv_rows(csv_text)

    assert len(records) == 1
    assert records[0]["quantity"] == 2
    assert records[0]["sku"] == "NB001"


def test_multiple_rows_grouped_into_one_sale():
    csv_text = (
        HEADER + "\n"
        "SALE-A,2026-12-07 10:00:00,NB001,2,\n"
        "SALE-A,2026-12-07 10:00:00,PEN001,3,"
    )

    records = validate_csv_rows(csv_text)
    transactions = group_sales_transactions(records)

    assert len(transactions) == 1
    assert len(transactions[0]["items"]) == 2


def test_invalid_transaction_does_not_block_valid_transaction():
    csv_text = (
        HEADER + "\n"
        "SALE-A,2026-12-07 10:00:00,NB001,2,\n"
        "SALE-B,2026-12-07 11:00:00,PEN001,-3,"
    )

    results = parse_csv_for_preview(csv_text)

    assert len(results["transactions"]) == 1
    assert results["transactions"][0]["sale_reference"] == "SALE-A"
    assert len(results["rejected"]) == 1
    assert results["rejected"][0]["sale_reference"] == "SALE-B"


def test_historical_sale_requires_unit_price():
    csv_text = (
        HEADER + "\n"
        "SALE-A,2026-12-07 10:00:00,NB001,2,"
    )

    with pytest.raises(ValueError, match="require unit price"):
        validate_csv_rows(csv_text, import_type="historical")

from services.import_service import preview_import_transactions


def test_unknown_sku_rejected(monkeypatch):
    """An unknown product must not enter the valid preview."""

    def fake_validate(transaction):
        if transaction["items"][0]["sku"] == "UNKNOWN999":
            raise ValueError("Unknown product SKU: UNKNOWN999")

        return [{"product_id": 1, "quantity": 1}]

    monkeypatch.setattr(
        "services.import_service.validate_import_transaction",
        fake_validate,
    )

    transactions = [
        {
            "sale_reference": "TEST-VALID-001",
            "sale_datetime": "2026-12-07 10:00:00",
            "items": [{"sku": "NB001", "quantity": 1}],
        },
        {
            "sale_reference": "TEST-INVALID-001",
            "sale_datetime": "2026-12-07 11:00:00",
            "items": [{"sku": "UNKNOWN999", "quantity": 1}],
        },
    ]

    result = preview_import_transactions(transactions)

    assert len(result["valid"]) == 1
    assert result["valid"][0]["sale_reference"] == "TEST-VALID-001"

    assert len(result["rejected"]) == 1
    assert result["rejected"][0]["sale_reference"] == "TEST-INVALID-001"
    assert "Unknown product SKU" in result["rejected"][0]["reason"]


def test_real_sku_lookup_and_duplicate_detection(tmp_path, monkeypatch):
    """Verify product lookup and duplicate checks against SQLite."""

    db_path = tmp_path / "import_test.db"

    with sqlite3.connect(db_path) as db:
        db.executescript(
            """
            CREATE TABLE Product (
                product_id INTEGER PRIMARY KEY,
                sku TEXT NOT NULL UNIQUE,
                is_active INTEGER NOT NULL
            );

            CREATE TABLE Sale (
                sale_id INTEGER PRIMARY KEY,
                sale_reference TEXT NOT NULL UNIQUE
            );

            INSERT INTO Product (product_id, sku, is_active)
            VALUES
                (1, 'NB001', 1),
                (2, 'PEN001', 1),
                (3, 'OLD001', 0);

            INSERT INTO Sale (sale_id, sale_reference)
            VALUES (1, 'SALE-001');
            """
        )

    def test_connection():
        connection = sqlite3.connect(db_path)
        connection.row_factory = sqlite3.Row
        return connection

    monkeypatch.setattr(import_service, "get_connection", test_connection)

    valid_sale = {
        "sale_reference": "SALE-002",
        "items": [
            {"sku": "NB001", "quantity": 2},
            {"sku": "PEN001", "quantity": 3},
        ],
    }

    assert import_service.validate_import_transaction(valid_sale) == [
        {"product_id": 1, "quantity": 2},
        {"product_id": 2, "quantity": 3},
    ]

    duplicate_sale = {
        "sale_reference": "SALE-001",
        "items": [{"sku": "NB001", "quantity": 1}],
    }

    with pytest.raises(ValueError, match="already exists"):
        import_service.validate_import_transaction(duplicate_sale)

    inactive_sale = {
        "sale_reference": "SALE-003",
        "items": [{"sku": "OLD001", "quantity": 1}],
    }

    with pytest.raises(ValueError, match="Inactive product SKU"):
        import_service.validate_import_transaction(inactive_sale)

    unknown_sale = {
        "sale_reference": "SALE-004",
        "items": [{"sku": "UNKNOWN999", "quantity": 1}],
    }

    with pytest.raises(ValueError, match="Unknown product SKU"):
        import_service.validate_import_transaction(unknown_sale)


from services.import_service import validate_unit_price


@pytest.mark.parametrize(
    "price_text,expected",
    [
        ("4.00", 400),
        ("1.50", 150),
        ("0", 0),
        ("12.99", 1299),
    ],
)
def test_valid_historical_prices(price_text, expected):
    assert validate_unit_price(price_text) == expected


@pytest.mark.parametrize(
    "price_text",
    ["", "abc", "-1.00", "1.999", "NaN", "Infinity"],
)
def test_invalid_historical_prices(price_text):
    with pytest.raises(ValueError):
        validate_unit_price(price_text)

@pytest.mark.parametrize(
    "invalid_price",
    ["abc", "-1.00", "1.999", "NaN", "Infinity"],
)
def test_historical_csv_rejects_invalid_prices(invalid_price):
    """Invalid historical prices must reject their transactions."""

    csv_text = (
        "sale_reference,sale_datetime,sku,quantity,unit_price\n"
        "SALE-VALID,2026-12-07 10:00:00,NB001,2,4.00\n"
        f"SALE-INVALID,2026-12-07 11:00:00,PEN001,3,{invalid_price}"
    )

    result = parse_csv_for_preview(csv_text, import_type="historical")

    assert len(result["transactions"]) == 1
    assert result["transactions"][0]["sale_reference"] == "SALE-VALID"

    assert len(result["rejected"]) == 1
    assert result["rejected"][0]["sale_reference"] == "SALE-INVALID"


def test_operational_import_requires_confirmation():
    """CSV sales cannot be imported without explicit confirmation."""

    with pytest.raises(ValueError, match="explicitly confirmed"):
        import_service.import_operational_sales(
            "sample CSV content",
            confirmed=False,
        )

def test_operational_import_accepts_and_rejects_independently(monkeypatch):
    """A failed sale must not prevent another valid sale from importing."""

    transactions = [
        {
            "sale_reference": "SALE-VALID",
            "sale_datetime": "2026-12-07 10:00:00",
            "items": [{"product_id": 1, "quantity": 2}],
        },
        {
            "sale_reference": "SALE-NOSTOCK",
            "sale_datetime": "2026-12-07 11:00:00",
            "items": [{"product_id": 2, "quantity": 999}],
        },
    ]

    def fake_preview(csv_text, import_type="operational"):
        return {
            "valid": transactions,
            "rejected": [],
        }

    def fake_record_sale(reference, items):
        if reference == "SALE-NOSTOCK":
            raise ValueError("Insufficient stock")

        return 42

    monkeypatch.setattr(
        import_service,
        "preview_csv_import",
        fake_preview,
    )

    monkeypatch.setattr(
        import_service,
        "record_sale",
        fake_record_sale,
    )

    result = import_service.import_operational_sales(
        "simulated CSV",
        confirmed=True,
    )

    assert result["accepted_count"] == 1
    assert result["rejected_count"] == 1

    assert result["accepted"][0]["sale_reference"] == "SALE-VALID"
    assert result["accepted"][0]["sale_id"] == 42

    assert result["rejected"][0]["sale_reference"] == "SALE-NOSTOCK"
    assert "Insufficient stock" in result["rejected"][0]["reason"]

def test_real_operational_import_updates_inventory(tmp_path, monkeypatch):
    """A confirmed CSV import should record sales and deduct stock."""

    from pathlib import Path
    from database import connection as database_connection

    # Create an isolated test database.
    test_db = tmp_path / "import_integration_test.db"

    schema_path = (
        Path(__file__).resolve().parents[1]
        / "database"
        / "schema.sql"
    )

    with sqlite3.connect(test_db) as db:
        db.executescript(schema_path.read_text(encoding="utf-8"))

    # Redirect all database connections to the temporary database.
    monkeypatch.setattr(
        database_connection,
        "DATABASE_PATH",
        test_db,
    )

    # Existing services imported get_connection directly,
    # so redirect their references as well.
    from services import sales_service

    monkeypatch.setattr(
        import_service,
        "get_connection",
        database_connection.get_connection,
    )
    monkeypatch.setattr(
        sales_service,
        "get_connection",
        database_connection.get_connection,
    )

    # Create a product and give it 10 units of stock.
    with database_connection.get_connection() as db:
        db.execute(
            """
            INSERT INTO Product (
                sku, product_name, category,
                selling_price_cents, reorder_threshold, is_active
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            ("NB001", "Notebook", "Stationery", 400, 5, 1),
        )

        product_id = db.execute(
            "SELECT product_id FROM Product WHERE sku = 'NB001'"
        ).fetchone()["product_id"]

        db.execute(
            """
            INSERT INTO Inventory (product_id, quantity_on_hand)
            VALUES (?, ?)
            """,
            (product_id, 10),
        )

    csv_text = (
        "sale_reference,sale_datetime,sku,quantity,unit_price\n"
        "IMPORT-001,2026-12-07 10:00:00,NB001,3,"
    )

    result = import_service.import_operational_sales(
        csv_text,
        confirmed=True,
    )

    assert result["accepted_count"] == 1
    assert result["rejected_count"] == 0

    # Verify that the sale was recorded.
    with database_connection.get_connection() as db:
        sale = db.execute(
            """
            SELECT sale_reference, total_amount_cents
            FROM Sale
            WHERE sale_reference = ?
            """,
            ("IMPORT-001",),
        ).fetchone()

        assert sale is not None
        assert sale["total_amount_cents"] == 1200

        # Inventory must decrease from 10 to 7.
        stock = db.execute(
            """
            SELECT quantity_on_hand
            FROM Inventory
            WHERE product_id = ?
            """,
            (product_id,),
        ).fetchone()

        assert stock["quantity_on_hand"] == 7

def test_real_import_rejects_insufficient_stock_independently(
    tmp_path, monkeypatch
):
    """Reject an oversized sale while accepting another valid sale."""

    from pathlib import Path
    from database import connection as database_connection
    from services import sales_service

    test_db = tmp_path / "import_stock_test.db"

    schema_path = (
        Path(__file__).resolve().parents[1]
        / "database"
        / "schema.sql"
    )

    with sqlite3.connect(test_db) as db:
        db.executescript(schema_path.read_text(encoding="utf-8"))

    monkeypatch.setattr(
        database_connection, "DATABASE_PATH", test_db
    )
    monkeypatch.setattr(
        import_service, "get_connection",
        database_connection.get_connection
    )
    monkeypatch.setattr(
        sales_service, "get_connection",
        database_connection.get_connection
    )

    with database_connection.get_connection() as db:
        db.execute(
            """
            INSERT INTO Product (
                sku, product_name, category,
                selling_price_cents, reorder_threshold, is_active
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            ("NB001", "Notebook", "Stationery", 400, 5, 1),
        )

        product_id = db.execute(
            "SELECT product_id FROM Product WHERE sku = 'NB001'"
        ).fetchone()["product_id"]

        db.execute(
            """
            INSERT INTO Inventory (product_id, quantity_on_hand)
            VALUES (?, ?)
            """,
            (product_id, 10),
        )

    csv_text = (
        "sale_reference,sale_datetime,sku,quantity,unit_price\n"
        "IMPORT-TOO-MANY,2026-12-07 10:00:00,NB001,20,\n"
        "IMPORT-VALID,2026-12-07 11:00:00,NB001,3,"
    )

    result = import_service.import_operational_sales(
        csv_text, confirmed=True
    )

    assert result["accepted_count"] == 1
    assert result["rejected_count"] == 1

    assert result["accepted"][0]["sale_reference"] == "IMPORT-VALID"
    assert result["rejected"][0]["sale_reference"] == "IMPORT-TOO-MANY"

    with database_connection.get_connection() as db:
        stock = db.execute(
            """
            SELECT quantity_on_hand
            FROM Inventory WHERE product_id = ?
            """,
            (product_id,),
        ).fetchone()

        assert stock["quantity_on_hand"] == 7

        sales_count = db.execute(
            "SELECT COUNT(*) FROM Sale"
        ).fetchone()[0]

        assert sales_count == 1

def test_reimport_does_not_duplicate_sales_or_stock(tmp_path, monkeypatch):
    """Reimporting the same sale must not deduct inventory twice."""

    from pathlib import Path
    from database import connection as database_connection
    from services import sales_service

    test_db = tmp_path / "duplicate_import_test.db"

    schema_path = (
        Path(__file__).resolve().parents[1]
        / "database"
        / "schema.sql"
    )

    with sqlite3.connect(test_db) as db:
        db.executescript(schema_path.read_text(encoding="utf-8"))

    monkeypatch.setattr(
        database_connection, "DATABASE_PATH", test_db
    )
    monkeypatch.setattr(
        import_service, "get_connection",
        database_connection.get_connection
    )
    monkeypatch.setattr(
        sales_service, "get_connection",
        database_connection.get_connection
    )

    with database_connection.get_connection() as db:
        db.execute(
            """
            INSERT INTO Product (
                sku, product_name, category,
                selling_price_cents, reorder_threshold, is_active
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            ("NB001", "Notebook", "Stationery", 400, 5, 1),
        )

        product_id = db.execute(
            "SELECT product_id FROM Product WHERE sku = 'NB001'"
        ).fetchone()["product_id"]

        db.execute(
            """
            INSERT INTO Inventory (product_id, quantity_on_hand)
            VALUES (?, ?)
            """,
            (product_id, 10),
        )

    csv_text = (
        "sale_reference,sale_datetime,sku,quantity,unit_price\n"
        "IMPORT-DUP-001,2026-12-07 10:00:00,NB001,3,"
    )

    first_result = import_service.import_operational_sales(
        csv_text, confirmed=True
    )

    second_result = import_service.import_operational_sales(
        csv_text, confirmed=True
    )

    
    assert first_result["accepted_count"] == 1

    assert second_result["accepted_count"] == 0
    assert second_result["rejected_count"] == 0
    assert second_result["skipped_count"] == 1
    assert second_result["skipped"][0]["sale_reference"] == "IMPORT-DUP-001"


    with database_connection.get_connection() as db:
        sale_count = db.execute(
            "SELECT COUNT(*) FROM Sale"
        ).fetchone()[0]

        stock = db.execute(
            """
            SELECT quantity_on_hand
            FROM Inventory
            WHERE product_id = ?
            """,
            (product_id,),
        ).fetchone()["quantity_on_hand"]

    assert sale_count == 1
    assert stock == 7

def test_import_multitem_sale_is_all_or_nothing(tmp_path, monkeypatch):
    """An invalid line must reject the entire multitem sale."""

    from pathlib import Path
    from database import connection as database_connection
    from services import sales_service

    test_db = tmp_path / "atomic_import_test.db"
    schema_path = (
        Path(__file__).resolve().parents[1]
        / "database"
        / "schema.sql"
    )

    with sqlite3.connect(test_db) as db:
        db.executescript(schema_path.read_text(encoding="utf-8"))

    monkeypatch.setattr(
        database_connection, "DATABASE_PATH", test_db
    )
    monkeypatch.setattr(
        import_service, "get_connection",
        database_connection.get_connection
    )
    monkeypatch.setattr(
        sales_service, "get_connection",
        database_connection.get_connection
    )

    with database_connection.get_connection() as db:
        db.executemany(
            """
            INSERT INTO Product (
                sku, product_name, category,
                selling_price_cents, reorder_threshold, is_active
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            [
                ("NB001", "Notebook", "Stationery", 400, 5, 1),
                ("PEN001", "Pen", "Stationery", 150, 5, 1),
            ],
        )

        products = db.execute(
            "SELECT product_id, sku FROM Product"
        ).fetchall()

        product_ids = {
            row["sku"]: row["product_id"]
            for row in products
        }

        db.executemany(
            """
            INSERT INTO Inventory (product_id, quantity_on_hand)
            VALUES (?, ?)
            """,
            [
                (product_ids["NB001"], 10),
                (product_ids["PEN001"], 5),
            ],
        )

    csv_text = (
        "sale_reference,sale_datetime,sku,quantity,unit_price\n"
        "IMPORT-ATOMIC,2026-12-07 10:00:00,NB001,2,\n"
        "IMPORT-ATOMIC,2026-12-07 10:00:00,PEN001,8,"
    )

    result = import_service.import_operational_sales(
        csv_text, confirmed=True
    )

    assert result["accepted_count"] == 0
    assert result["rejected_count"] == 1

    with database_connection.get_connection() as db:
        balances = {
            row["sku"]: row["quantity_on_hand"]
            for row in db.execute(
                """
                SELECT p.sku, i.quantity_on_hand
                FROM Product p
                JOIN Inventory i ON p.product_id = i.product_id
                """
            ).fetchall()
        }

        sale_count = db.execute(
            "SELECT COUNT(*) FROM Sale"
        ).fetchone()[0]

    assert balances == {"NB001": 10, "PEN001": 5}
    assert sale_count == 0
