
from services.sales_service import record_sale
from decimal import Decimal, InvalidOperation
"""CSV sales import and validation service."""

import csv
import io
from collections import OrderedDict
from datetime import datetime

from database.connection import get_connection
from services.sales_service import record_sale


REQUIRED_COLUMNS = {
    "sale_reference",
    "sale_datetime",
    "sku",
    "quantity",
    "unit_price",
}


def validate_csv_structure(csv_text):
    """Check that a CSV file contains the expected columns."""

    if not isinstance(csv_text, str) or not csv_text.strip():
        raise ValueError("CSV file cannot be empty.")

    reader = csv.DictReader(io.StringIO(csv_text, newline=""))

    if reader.fieldnames is None:
        raise ValueError("CSV file has no column headers.")

    headers = [name.strip() for name in reader.fieldnames]

    if len(headers) != len(set(headers)):
        raise ValueError("CSV file contains duplicate column names.")

    missing = REQUIRED_COLUMNS - set(headers)

    if missing:
        raise ValueError(
            "Missing required CSV columns: " + ", ".join(sorted(missing))
        )

    return True


def validate_csv_rows(csv_text, import_type="operational"):
    """Validate CSV rows and return normalized sale records."""

    if import_type not in ("operational", "historical"):
        raise ValueError("Invalid import type.")

    validate_csv_structure(csv_text)

    reader = csv.DictReader(io.StringIO(csv_text, newline=""))
    records = []

    for row_number, row in enumerate(reader, start=2):
        if None in row:
            raise ValueError(
                f"Row {row_number}: Too many CSV fields."
            )

        reference = (row["sale_reference"] or "").strip()
        sale_datetime = (row["sale_datetime"] or "").strip()
        sku = (row["sku"] or "").strip()
        quantity_text = (row["quantity"] or "").strip()
        price_text = (row["unit_price"] or "").strip()

        if not reference or not sku:
            raise ValueError(
                f"Row {row_number}: Sale reference and SKU are required."
            )

        try:
            datetime.strptime(sale_datetime, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            raise ValueError(
                f"Row {row_number}: Invalid sale date/time."
            ) from None

        if not quantity_text.isdigit() or int(quantity_text) <= 0:
            raise ValueError(
                f"Row {row_number}: Quantity must be a positive integer."
            )
        
        if import_type == "historical":
            if not price_text:
                raise ValueError(
                    f"Row {row_number}: Historical sales require unit price."
                )

            try:
                validate_unit_price(price_text)
            except ValueError as error:
                raise ValueError(
                    f"Row {row_number}: {error}"
                ) from None
 
     

        records.append(
            {
                "sale_reference": reference,
                "sale_datetime": sale_datetime,
                "sku": sku,
                "quantity": int(quantity_text),
                "unit_price": price_text,
            }
        )

    if not records:
        raise ValueError("CSV file contains no sales records.")

    return records


def group_sales_transactions(records):
    """Group validated CSV rows into complete sales transactions."""

    transactions = OrderedDict()

    for record in records:
        reference = record["sale_reference"]

        if reference not in transactions:
            transactions[reference] = {
                "sale_reference": reference,
                "sale_datetime": record["sale_datetime"],
                "items": [],
            }

        transaction = transactions[reference]

        if record["sale_datetime"] != transaction["sale_datetime"]:
            raise ValueError(
                f"Sale {reference}: inconsistent transaction dates."
            )

        if any(
            item["sku"] == record["sku"]
            for item in transaction["items"]
        ):
            raise ValueError(
                f"Sale {reference}: duplicate SKU within transaction."
            )

        transaction["items"].append(
            {
                "sku": record["sku"],
                "quantity": record["quantity"],
                "unit_price": record["unit_price"],
            }
        )

    return list(transactions.values())


def resolve_transaction_products(transaction):
    """Convert a CSV transaction's SKUs into product IDs."""

    connection = get_connection()

    try:
        resolved_items = []

        for item in transaction["items"]:
            product = connection.execute(
                """
                SELECT product_id, is_active
                FROM Product
                WHERE sku = ?
                """,
                (item["sku"],),
            ).fetchone()

            if product is None:
                raise ValueError(
                    f"Unknown product SKU: {item['sku']}"
                )

            if product["is_active"] != 1:
                raise ValueError(
                    f"Inactive product SKU: {item['sku']}"
                )

            resolved_items.append(
                {
                    "product_id": product["product_id"],
                    "quantity": item["quantity"],
                }
            )

        return resolved_items

    finally:
        connection.close()

def validate_import_transaction(transaction):
    """Validate an operational transaction before recording it."""

    reference = transaction["sale_reference"]

    if not transaction["items"]:
        raise ValueError(f"Sale {reference}: no products supplied.")

    connection = get_connection()

    try:
        existing = connection.execute(
            """
            SELECT sale_id
            FROM Sale
            WHERE sale_reference = ?
            """,
            (reference,),
        ).fetchone()

        if existing is not None:
            raise ValueError(
                f"Sale {reference}: already exists in the database."
            )

    finally:
        connection.close()

    # Resolve and validate product references.
    return resolve_transaction_products(transaction)

def preview_import_transactions(transactions):
    """Preview valid and rejected operational sales transactions."""

    results = {
        "valid": [],
        "rejected": [],
    }

    for transaction in transactions:
        reference = transaction["sale_reference"]

        try:
            resolved_items = validate_import_transaction(transaction)

            results["valid"].append(
                {
                    "sale_reference": reference,
                    "sale_datetime": transaction["sale_datetime"],
                    "items": resolved_items,
                }
            )

        except (ValueError, TypeError) as error:
            results["rejected"].append(
                {
                    "sale_reference": reference,
                    "reason": str(error),
                }
            )

    return results

def parse_csv_for_preview(csv_text, import_type="operational"):
    """Parse CSV rows and isolate invalid transactions."""

    if import_type not in ("operational", "historical"):
        raise ValueError("Invalid import type.")

    validate_csv_structure(csv_text)

    reader = csv.DictReader(io.StringIO(csv_text, newline=""))

    grouped_rows = OrderedDict()

    for row_number, row in enumerate(reader, start=2):
        reference = (row.get("sale_reference") or "").strip()

        if not reference:
            raise ValueError(
                f"Row {row_number}: Sale reference is required."
            )

        grouped_rows.setdefault(reference, []).append(
            (row_number, row)
        )

    valid_transactions = []
    rejected_transactions = []

    for reference, numbered_rows in grouped_rows.items():
        try:
            normalized_rows = []

            for row_number, row in numbered_rows:
                if None in row:
                    raise ValueError(
                        f"Row {row_number}: Too many CSV fields."
                    )

                single_row_csv = io.StringIO()
                writer = csv.DictWriter(
                    single_row_csv,
                    fieldnames=list(REQUIRED_COLUMNS),
                )

                writer.writeheader()
                writer.writerow({
                    column: row.get(column, "")
                    for column in REQUIRED_COLUMNS
                })

                normalized_rows.extend(
                    validate_csv_rows(
                        single_row_csv.getvalue(),
                        import_type=import_type,
                    )
                )

            grouped = group_sales_transactions(normalized_rows)
            valid_transactions.extend(grouped)

        except (ValueError, TypeError) as error:
            rejected_transactions.append({
                "sale_reference": reference,
                "reason": str(error),
            })

    return {
        "transactions": valid_transactions,
        "rejected": rejected_transactions,
    }

def preview_csv_import(csv_text, import_type="operational"):
    """Prepare a complete CSV import preview without saving sales."""

    parsed = parse_csv_for_preview(
        csv_text,
        import_type=import_type,
    )

    if import_type == "historical":
        raise NotImplementedError(
            "Historical CSV preview is not implemented yet."
        )

    checked = preview_import_transactions(parsed["transactions"])

    return {
        "valid": checked["valid"],
        "rejected": parsed["rejected"] + checked["rejected"],
        "valid_count": len(checked["valid"]),
        "rejected_count": (
            len(parsed["rejected"]) + len(checked["rejected"])
        ),
    }

def validate_unit_price(price_text):
    """Convert a historical selling price to integer cents."""

    if not isinstance(price_text, str) or not price_text.strip():
        raise ValueError("Unit price is required.")

    text = price_text.strip()

    try:
        price = Decimal(text)
    except InvalidOperation:
        raise ValueError("Unit price must be numeric.") from None

    if not price.is_finite() or price < 0:
        raise ValueError("Unit price must be a nonnegative finite amount.")

    if price.as_tuple().exponent < -2:
        raise ValueError("Unit price cannot exceed two decimal places.")

    return int(price * 100)


def import_operational_sales(csv_text, confirmed=False):
    """Import validated operational sales after explicit confirmation."""

    if not confirmed:
        raise ValueError("Import must be explicitly confirmed.")

    preview = preview_csv_import(csv_text, import_type="operational")

    results = {
        "accepted": [],
        "rejected": list(preview["rejected"]),
        "skipped": [],
    }

    # Classify existing sale references as skipped.
    remaining_rejections = []

    for item in results["rejected"]:
        if "already exists in the database" in item["reason"]:
            results["skipped"].append(item)
        else:
            remaining_rejections.append(item)

    results["rejected"] = remaining_rejections

    for transaction in preview["valid"]:
        reference = transaction["sale_reference"]

        try:
            sale_id = record_sale(
                reference,
                transaction["items"],
            )

            results["accepted"].append(
                {
                    "sale_reference": reference,
                    "sale_id": sale_id,
                }
            )

        except (ValueError, TypeError) as error:
            results["rejected"].append(
                {
                    "sale_reference": reference,
                    "reason": str(error),
                }
            )

    results["accepted_count"] = len(results["accepted"])
    results["rejected_count"] = len(results["rejected"])
    results["skipped_count"] = len(results["skipped"])

    return results
