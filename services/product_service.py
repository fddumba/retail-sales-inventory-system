
import sqlite3

from database.connection import get_connection


def register_product(sku, product_name, selling_price_cents,
                     reorder_threshold=0, category=None):
    """Register a product and initialize its inventory to zero."""

    # Validate product information.
    if not isinstance(sku, str) or not sku.strip():
        raise ValueError("SKU cannot be empty.")

    if not isinstance(product_name, str) or not product_name.strip():
        raise ValueError("Product name cannot be empty.")

    if type(selling_price_cents) is not int or selling_price_cents < 0:
        raise ValueError("Selling price must be a nonnegative integer in cents.")

    if type(reorder_threshold) is not int or reorder_threshold < 0:
        raise ValueError("Reorder threshold must be a nonnegative integer.")

    connection = get_connection()

    try:
        with connection:
            cursor = connection.execute(
                """
                INSERT INTO Product
                (sku, product_name, category,
                 selling_price_cents, reorder_threshold)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    sku.strip(),
                    product_name.strip(),
                    category,
                    selling_price_cents,
                    reorder_threshold,
                ),
            )

            product_id = cursor.lastrowid

            connection.execute(
                """
                INSERT INTO Inventory
                (product_id, quantity_on_hand)
                VALUES (?, ?)
                """,
                (product_id, 0),
            )

        return product_id

    finally:
        connection.close()

def list_products():
    """Retrieve all registered products with current stock balances."""
    connection = get_connection()

    try:
        rows = connection.execute(
            """
            SELECT
                p.product_id,
                p.sku,
                p.product_name,
                p.category,
                p.selling_price_cents,
                p.reorder_threshold,
                p.is_active,
                i.quantity_on_hand
            FROM Product AS p
            JOIN Inventory AS i
                ON p.product_id = i.product_id
            ORDER BY p.product_name, p.product_id
            """
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()
