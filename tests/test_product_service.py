import pytest
import sqlite3
from pathlib import Path

from services import product_service


def test_register_product_creates_zero_inventory(tmp_path, monkeypatch):
    """Registering a product must also create zero opening stock."""

    # Create a separate database used only for this test.
    db_path = tmp_path / "test_store.db"

    schema_path = (
        Path(__file__).resolve().parents[1]
        / "database"
        / "schema.sql"
    )

    with sqlite3.connect(db_path) as db:
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript(schema_path.read_text(encoding="utf-8"))

    # Redirect the Product Service to our test database.
    def test_connection():
        db = sqlite3.connect(db_path)
        db.execute("PRAGMA foreign_keys = ON")
        db.row_factory = sqlite3.Row
        return db

    monkeypatch.setattr(product_service, "get_connection", test_connection)

    # Register a notebook.
    product_id = product_service.register_product(
        sku="NB001",
        product_name="Notebook",
        selling_price_cents=400,
        reorder_threshold=5,
    )

    # Check both database records.
    with test_connection() as db:
        product = db.execute(
            "SELECT * FROM Product WHERE product_id = ?",
            (product_id,),
        ).fetchone()

        inventory = db.execute(
            "SELECT * FROM Inventory WHERE product_id = ?",
            (product_id,),
        ).fetchone()

        assert product["sku"] == "NB001"
        assert product["product_name"] == "Notebook"
        assert product["selling_price_cents"] == 400
        assert inventory["quantity_on_hand"] == 0

def test_register_duplicate_sku_rejected(tmp_path, monkeypatch):
    """The Product Service must reject duplicate SKUs."""

    db_path = tmp_path / "test_store.db"

    schema_path = (
        Path(__file__).resolve().parents[1]
        / "database"
        / "schema.sql"
    )

    with sqlite3.connect(db_path) as db:
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript(schema_path.read_text(encoding="utf-8"))

    def test_connection():
        db = sqlite3.connect(db_path)
        db.execute("PRAGMA foreign_keys = ON")
        db.row_factory = sqlite3.Row
        return db

    monkeypatch.setattr(product_service, "get_connection", test_connection)

    product_service.register_product(
        sku="NB001",
        product_name="Notebook",
        selling_price_cents=400,
    )

    with pytest.raises(sqlite3.IntegrityError):
        product_service.register_product(
            sku="NB001",
            product_name="Another Notebook",
            selling_price_cents=500,
        )

    with test_connection() as db:
        count = db.execute(
            "SELECT COUNT(*) FROM Product WHERE sku = ?",
            ("NB001",),
        ).fetchone()[0]

        assert count == 1

@pytest.mark.parametrize(
    "sku, product_name, price, threshold",
    [
        ("", "Notebook", 400, 5),
        ("NB001", "", 400, 5),
        ("NB001", "Notebook", -100, 5),
        ("NB001", "Notebook", 400, -1),
        ("NB001", "Notebook", 4.50, 5),
    ],
)
def test_invalid_product_inputs_rejected(
    sku, product_name, price, threshold
):
    """Invalid product information must raise ValueError."""

    with pytest.raises(ValueError):
        product_service.register_product(
            sku=sku,
            product_name=product_name,
            selling_price_cents=price,
            reorder_threshold=threshold,
        )

def test_product_registration_rolls_back_if_inventory_fails(
    tmp_path, monkeypatch
):
    """A failed inventory insert must undo product registration."""

    db_path = tmp_path / "rollback_test.db"

    schema_path = (
        Path(__file__).resolve().parents[1]
        / "database"
        / "schema.sql"
    )

    with sqlite3.connect(db_path) as db:
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript(schema_path.read_text(encoding="utf-8"))

        # Deliberately reject every inventory insertion.
        db.execute(
            """
            CREATE TRIGGER reject_inventory_insert
            BEFORE INSERT ON Inventory
            BEGIN
                SELECT RAISE(ABORT, 'Simulated inventory failure');
            END;
            """
        )

    def test_connection():
        db = sqlite3.connect(db_path)
        db.execute("PRAGMA foreign_keys = ON")
        db.row_factory = sqlite3.Row
        return db

    monkeypatch.setattr(product_service, "get_connection", test_connection)

    with pytest.raises(sqlite3.IntegrityError):
        product_service.register_product(
            sku="NB002",
            product_name="Exercise Book",
            selling_price_cents=350,
        )

    # Check that the failed registration left no product.
    with test_connection() as db:
        product_count = db.execute(
            "SELECT COUNT(*) FROM Product WHERE sku = ?",
            ("NB002",),
        ).fetchone()[0]

        assert product_count == 0

def test_list_products_returns_inventory(tmp_path, monkeypatch):
    """Product retrieval must include current inventory balances."""

    db_path = tmp_path / "test_store.db"

    schema_path = (
        Path(__file__).resolve().parents[1]
        / "database"
        / "schema.sql"
    )

    with sqlite3.connect(db_path) as db:
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript(schema_path.read_text(encoding="utf-8"))

    def test_connection():
        db = sqlite3.connect(db_path)
        db.execute("PRAGMA foreign_keys = ON")
        db.row_factory = sqlite3.Row
        return db

    monkeypatch.setattr(product_service, "get_connection", test_connection)

    # Register two products.
    notebook_id = product_service.register_product(
        sku="NB001",
        product_name="Notebook",
        selling_price_cents=400,
        reorder_threshold=5,
    )

    product_service.register_product(
        sku="PEN001",
        product_name="Pen",
        selling_price_cents=150,
        reorder_threshold=10,
    )

    # Simulate an existing stock balance for the notebook.
    with test_connection() as db:
        db.execute(
            """
            UPDATE Inventory
            SET quantity_on_hand = ?
            WHERE product_id = ?
            """,
            (25, notebook_id),
        )

    # Retrieve products using the actual service function.
    products = product_service.list_products()

    assert len(products) == 2

    products_by_sku = {
        product["sku"]: product for product in products
    }

    assert products_by_sku["NB001"]["product_name"] == "Notebook"
    assert products_by_sku["NB001"]["selling_price_cents"] == 400
    assert products_by_sku["NB001"]["quantity_on_hand"] == 25

    assert products_by_sku["PEN001"]["product_name"] == "Pen"
    assert products_by_sku["PEN001"]["quantity_on_hand"] == 0
