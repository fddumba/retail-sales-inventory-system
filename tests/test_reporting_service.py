
"""Automated tests for the reporting service."""

import sqlite3

import pytest

from services import reporting_service


@pytest.fixture
def reporting_db(tmp_path, monkeypatch):
    """Create an isolated database for reporting tests."""

    db_path = tmp_path / "reporting_test.db"

    with sqlite3.connect(db_path) as db:
        db.executescript(
            """
            CREATE TABLE Product (
                product_id INTEGER PRIMARY KEY,
                sku TEXT NOT NULL,
                product_name TEXT NOT NULL,
                category TEXT,
                reorder_threshold INTEGER NOT NULL,
                is_active INTEGER NOT NULL
            );

            CREATE TABLE Inventory (
                product_id INTEGER PRIMARY KEY,
                quantity_on_hand INTEGER NOT NULL
            );

            
CREATE TABLE Sale (
    sale_id INTEGER PRIMARY KEY,
    sale_reference TEXT NOT NULL UNIQUE,
    sale_datetime TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    total_amount_cents INTEGER NOT NULL,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);


            
CREATE TABLE SaleItem (
    sale_item_id INTEGER PRIMARY KEY,
    sale_id INTEGER NOT NULL,
    product_id INTEGER,
    quantity INTEGER NOT NULL,
    unit_price_cents INTEGER,
    line_total_cents INTEGER
);

            """
        )

    def test_connection():
        connection = sqlite3.connect(db_path)
        connection.row_factory = sqlite3.Row
        return connection

    monkeypatch.setattr(
        reporting_service,
        "get_connection",
        test_connection,
    )

    return db_path


def test_empty_database_summary(reporting_db):
    """All dashboard indicators should be zero initially."""

    summary = reporting_service.get_dashboard_summary()

    assert summary["total_sales"] == 0
    assert summary["total_revenue_cents"] == 0
    assert summary["total_units_sold"] == 0
    assert summary["total_products"] == 0
    assert summary["total_stock_units"] == 0
    assert summary["low_stock_products"] == 0

    assert reporting_service.get_low_stock_products() == []


def test_completed_sale_summary(reporting_db):
    """Completed sales should contribute to dashboard KPIs."""

    with sqlite3.connect(reporting_db) as db:
        db.executemany(
            """
            INSERT INTO Product
            (product_id, sku, product_name,
             reorder_threshold, is_active)
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (1, "NB001", "Notebook", 5, 1),
                (2, "PEN001", "Pen", 5, 1),
            ],
        )

        db.executemany(
            """
            INSERT INTO Inventory
            (product_id, quantity_on_hand)
            VALUES (?, ?)
            """,
            [(1, 27), (2, 18)],
        )

        
         
        db.execute(
            """
            INSERT INTO Sale
            (sale_id, sale_reference, status, total_amount_cents)
            VALUES (1, 'TEST-SALE-001', 'COMPLETED', 1500)
            """
        )


        db.executemany(
            """
            INSERT INTO SaleItem
            (sale_item_id, sale_id, quantity)
            VALUES (?, ?, ?)
            """,
            [(1, 1, 3), (2, 1, 2)],
        )

    summary = reporting_service.get_dashboard_summary()

    assert summary["total_sales"] == 1
    assert summary["total_revenue_cents"] == 1500
    assert summary["total_units_sold"] == 5
    assert summary["total_products"] == 2
    assert summary["total_stock_units"] == 45
    assert summary["low_stock_products"] == 0


def test_low_stock_alerts(reporting_db):
    """Products at or below their thresholds need attention."""

    with sqlite3.connect(reporting_db) as db:
        db.executemany(
            """
            INSERT INTO Product
            (product_id, sku, product_name,
             reorder_threshold, is_active)
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (1, "NB001", "Notebook", 5, 1),
                (2, "PEN001", "Pen", 5, 1),
                (3, "OLD001", "Old Product", 5, 0),
            ],
        )

        db.executemany(
            """
            INSERT INTO Inventory
            (product_id, quantity_on_hand)
            VALUES (?, ?)
            """,
            [(1, 5), (2, 2), (3, 0)],
        )

    summary = reporting_service.get_dashboard_summary()
    alerts = reporting_service.get_low_stock_products()

    assert summary["low_stock_products"] == 2
    assert len(alerts) == 2
    assert [item["sku"] for item in alerts] == [
        "PEN001",
        "NB001",
    ]
    assert all(item["sku"] != "OLD001" for item in alerts)


def test_sales_transaction_report(reporting_db):
    """Sales report should return completed transaction details."""

    connection = sqlite3.connect(reporting_db)

    try:
        connection.execute(
            """
            INSERT INTO Sale (
                sale_reference,
                total_amount_cents,
                status
            )
            VALUES (?, ?, ?)
            """,
            ("TEST-SALE-001", 1500, "COMPLETED"),
        )
        connection.commit()
    finally:
        connection.close()

    sales = reporting_service.get_sales_report()

    assert len(sales) == 1
    assert sales[0]["sale_reference"] == "TEST-SALE-001"
    assert sales[0]["status"] == "COMPLETED"
    assert sales[0]["total_amount_cents"] == 1500
    assert sales[0]["sale_datetime"] is not None


def test_detailed_sales_report(reporting_db):
    """Detailed sales report should return correct sale line items."""

    with sqlite3.connect(reporting_db) as db:
        db.executemany(
            """
            INSERT INTO Product
            (product_id, sku, product_name, reorder_threshold, is_active)
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (1, "NB001", "Notebook", 5, 1),
                (2, "PEN001", "Pen", 5, 1),
            ],
        )

        db.execute(
            """
            INSERT INTO Sale
            (sale_id, sale_reference, status, total_amount_cents)
            VALUES (1, 'DETAIL-001', 'COMPLETED', 1500)
            """
        )

        db.executemany(
            """
            INSERT INTO SaleItem
            (sale_item_id, sale_id, product_id, quantity,
             unit_price_cents, line_total_cents)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            [
                (1, 1, 1, 3, 400, 1200),
                (2, 1, 2, 2, 150, 300),
            ],
        )

    details = reporting_service.get_sales_detail_report()

    assert len(details) == 2

    by_sku = {item["sku"]: item for item in details}

    assert by_sku["NB001"]["product_name"] == "Notebook"
    assert by_sku["NB001"]["quantity"] == 3
    assert by_sku["NB001"]["unit_price_cents"] == 400
    assert by_sku["NB001"]["line_total_cents"] == 1200

    assert by_sku["PEN001"]["product_name"] == "Pen"
    assert by_sku["PEN001"]["quantity"] == 2
    assert by_sku["PEN001"]["unit_price_cents"] == 150
    assert by_sku["PEN001"]["line_total_cents"] == 300


def test_current_inventory_report(reporting_db):
    """Inventory report should return quantities and stock statuses."""

    with sqlite3.connect(reporting_db) as db:
        db.executemany(
            """
            INSERT INTO Product
            (product_id, sku, product_name, reorder_threshold, is_active)
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (1, "NB001", "Notebook", 5, 1),
                (2, "PEN001", "Pen", 5, 1),
            ],
        )

        db.executemany(
            """
            INSERT INTO Inventory
            (product_id, quantity_on_hand)
            VALUES (?, ?)
            """,
            [
                (1, 27),
                (2, 3),
            ],
        )

    inventory = reporting_service.get_inventory_report()

    assert len(inventory) == 2

    by_sku = {item["sku"]: item for item in inventory}

    assert by_sku["NB001"]["product_name"] == "Notebook"
    assert by_sku["NB001"]["quantity_on_hand"] == 27
    assert by_sku["NB001"]["reorder_threshold"] == 5
    assert by_sku["NB001"]["stock_status"] == "IN STOCK"

    assert by_sku["PEN001"]["product_name"] == "Pen"
    assert by_sku["PEN001"]["quantity_on_hand"] == 3
    assert by_sku["PEN001"]["reorder_threshold"] == 5
    assert by_sku["PEN001"]["stock_status"] == "LOW STOCK"
