
from database.connection import get_connection


def record_opening_stock(product_id, quantity):
    """Record opening inventory once for an existing product."""

    if type(product_id) is not int or product_id <= 0:
        raise ValueError("Product ID must be a positive integer.")

    if type(quantity) is not int or quantity <= 0:
        raise ValueError("Opening quantity must be a positive integer.")

    connection = get_connection()

    try:
        with connection:
            # Lock for writing before checking inventory.
            connection.execute("BEGIN IMMEDIATE")

            inventory = connection.execute(
                """
                SELECT quantity_on_hand
                FROM Inventory
                WHERE product_id = ?
                """,
                (product_id,),
            ).fetchone()

            if inventory is None:
                raise ValueError("Product inventory record not found.")

            previous_movements = connection.execute(
                """
                SELECT COUNT(*)
                FROM StockMovement
                WHERE product_id = ?
                """,
                (product_id,),
            ).fetchone()[0]

            if previous_movements > 0:
                raise ValueError(
                    "Stock activity already exists. "
                    "Use a stock receipt instead."
                )

            if inventory["quantity_on_hand"] != 0:
                raise ValueError(
                    "Opening stock requires a zero inventory balance."
                )

            connection.execute(
                """
                UPDATE Inventory
                SET quantity_on_hand = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE product_id = ?
                """,
                (quantity, product_id),
            )

            connection.execute(
                """
                INSERT INTO StockMovement
                (product_id, movement_type, quantity_change, note)
                VALUES (?, 'OPENING', ?, ?)
                """,
                (product_id, quantity, "Initial stock balance"),
            )

        return quantity

    finally:
        connection.close()

def record_stock_receipt(product_id, quantity, note=None):
    """Increase inventory and record a traceable stock receipt."""

    if type(product_id) is not int or product_id <= 0:
        raise ValueError("Product ID must be a positive integer.")

    if type(quantity) is not int or quantity <= 0:
        raise ValueError("Receipt quantity must be a positive integer.")

    connection = get_connection()

    try:
        with connection:
            connection.execute("BEGIN IMMEDIATE")

            inventory = connection.execute(
                """
                SELECT quantity_on_hand
                FROM Inventory
                WHERE product_id = ?
                """,
                (product_id,),
            ).fetchone()

            if inventory is None:
                raise ValueError("Product inventory record not found.")

            new_quantity = inventory["quantity_on_hand"] + quantity

            connection.execute(
                """
                UPDATE Inventory
                SET quantity_on_hand = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE product_id = ?
                """,
                (new_quantity, product_id),
            )

            connection.execute(
                """
                INSERT INTO StockMovement
                (product_id, movement_type, quantity_change, note)
                VALUES (?, 'RECEIPT', ?, ?)
                """,
                (product_id, quantity, note),
            )

        return new_quantity

    finally:
        connection.close()
