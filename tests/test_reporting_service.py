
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
                reorder_threshold INTEGER NOT NULL,
                is_active INTEGER NOT NULL
            );

            CREATE TABLE Inventory (
                product_id INTEGER PRIMARY KEY,
                quantity_on_hand INTEGER NOT NULL
            );

            CREATE TABLE Sale (
                sale_id INTEGER PRIMARY KEY,
                status TEXT NOT NULL,
                total_amount_cents INTEGER NOT NULL
            );

            CREATE TABLE SaleItem (
                sale_item_id INTEGER PRIMARY KEY,
                sale_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL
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
            (sale_id, status, total_amount_cents)
            VALUES (1, 'COMPLETED', 1500)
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
