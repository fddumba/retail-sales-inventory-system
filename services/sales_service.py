
import sqlite3

from database.connection import get_connection


def record_sale(sale_reference, items):
    """Record a complete sale and deduct inventory atomically."""

    # Validate the sale reference.
    if not isinstance(sale_reference, str) or not sale_reference.strip():
        raise ValueError("Sale reference cannot be empty.")

    # A sale must contain at least one item.
    if not isinstance(items, list) or not items:
        raise ValueError("A sale must contain at least one item.")

    # Validate items before opening the database.
    seen_products = set()

    for item in items:
        if not isinstance(item, dict):
            raise ValueError("Each item must be a dictionary.")

        product_id = item.get("product_id")
        quantity = item.get("quantity")

        if type(product_id) is not int or product_id <= 0:
            raise ValueError("Product ID must be a positive integer.")

        if type(quantity) is not int or quantity <= 0:
            raise ValueError("Sale quantity must be a positive integer.")

        if product_id in seen_products:
            raise ValueError("Duplicate products in one sale are not allowed.")

        seen_products.add(product_id)

    connection = get_connection()

    try:
        with connection:
            # Acquire a write lock before checking stock levels.
            connection.execute("BEGIN IMMEDIATE")

            validated_items = []
            total_amount_cents = 0

            # Validate all products and stock balances first.
            for item in items:
                product_id = item["product_id"]
                quantity = item["quantity"]

                product = connection.execute(
                    """
                    SELECT
                        p.product_id,
                        p.selling_price_cents,
                        p.is_active,
                        i.quantity_on_hand
                    FROM Product AS p
                    JOIN Inventory AS i
                        ON p.product_id = i.product_id
                    WHERE p.product_id = ?
                    """,
                    (product_id,),
                ).fetchone()

                if product is None:
                    raise ValueError(
                        f"Product {product_id} does not exist."
                    )

                if product["is_active"] != 1:
                    raise ValueError(
                        f"Product {product_id} is inactive."
                    )

                if product["quantity_on_hand"] < quantity:
                    raise ValueError(
                        f"Insufficient stock for product {product_id}."
                    )

                unit_price = product["selling_price_cents"]
                line_total = unit_price * quantity
                total_amount_cents += line_total

                validated_items.append(
                    {
                        "product_id": product_id,
                        "quantity": quantity,
                        "unit_price_cents": unit_price,
                        "line_total_cents": line_total,
                    }
                )

            # Create the sale header.
            cursor = connection.execute(
                """
                INSERT INTO Sale
                (sale_reference, total_amount_cents)
                VALUES (?, ?)
                """,
                (sale_reference.strip(), total_amount_cents),
            )

            sale_id = cursor.lastrowid

            # Save each item and its inventory movement.
            for item in validated_items:
                cursor = connection.execute(
                    """
                    INSERT INTO SaleItem
                    (sale_id, product_id, quantity,
                     unit_price_cents, line_total_cents)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        sale_id,
                        item["product_id"],
                        item["quantity"],
                        item["unit_price_cents"],
                        item["line_total_cents"],
                    ),
                )

                sale_item_id = cursor.lastrowid

                connection.execute(
                    """
                    UPDATE Inventory
                    SET quantity_on_hand = quantity_on_hand - ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE product_id = ?
                    """,
                    (item["quantity"], item["product_id"]),
                )

                connection.execute(
                    """
                    INSERT INTO StockMovement
                    (product_id, movement_type,
                     quantity_change, sale_item_id)
                    VALUES (?, 'SALE', ?, ?)
                    """,
                    (
                        item["product_id"],
                        -item["quantity"],
                        sale_item_id,
                    ),
                )

        return sale_id

    finally:
        connection.close()
