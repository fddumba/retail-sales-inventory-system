
"""Reporting functions for the Retail Sales & Inventory System."""

from database.connection import get_connection


def get_dashboard_summary():
    """Retrieve key business performance indicators."""

    connection = get_connection()

    try:
        sales = connection.execute(
            """
            SELECT
                COUNT(*) AS total_sales,
                COALESCE(SUM(total_amount_cents), 0) AS total_revenue_cents
            FROM Sale
            WHERE status = 'COMPLETED'
            """
        ).fetchone()

        units = connection.execute(
            """
            SELECT
                COALESCE(SUM(si.quantity), 0) AS total_units_sold
            FROM SaleItem AS si
            JOIN Sale AS s ON si.sale_id = s.sale_id
            WHERE s.status = 'COMPLETED'
            """
        ).fetchone()

        inventory = connection.execute(
            """
            SELECT
                COUNT(*) AS total_products,
                COALESCE(SUM(i.quantity_on_hand), 0) AS total_stock_units,
                SUM(
                    CASE
                        WHEN i.quantity_on_hand <= p.reorder_threshold
                        THEN 1
                        ELSE 0
                    END
                ) AS low_stock_products
            FROM Product AS p
            JOIN Inventory AS i
                ON p.product_id = i.product_id
            WHERE p.is_active = 1
            """
        ).fetchone()

        return {
            "total_sales": sales["total_sales"],
            "total_revenue_cents": sales["total_revenue_cents"],
            "total_units_sold": units["total_units_sold"],
            "total_products": inventory["total_products"],
            "total_stock_units": inventory["total_stock_units"],
            "low_stock_products": inventory["low_stock_products"] or 0,
        }

    finally:
        connection.close()


def get_low_stock_products():
    """Return active products at or below reorder thresholds."""

    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT
                p.sku,
                p.product_name,
                i.quantity_on_hand,
                p.reorder_threshold
            FROM Product AS p
            JOIN Inventory AS i
                ON p.product_id = i.product_id
            WHERE p.is_active = 1
              AND i.quantity_on_hand <= p.reorder_threshold
            ORDER BY i.quantity_on_hand, p.product_name
            """
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()
