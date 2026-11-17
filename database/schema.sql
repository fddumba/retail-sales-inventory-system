
CREATE TABLE IF NOT EXISTS Product (
    product_id INTEGER PRIMARY KEY,
    sku TEXT NOT NULL UNIQUE,
    product_name TEXT NOT NULL,
    category TEXT,
    selling_price_cents INTEGER NOT NULL
        CHECK (selling_price_cents >= 0),
    reorder_threshold INTEGER NOT NULL DEFAULT 0
        CHECK (reorder_threshold >= 0),
    is_active INTEGER NOT NULL DEFAULT 1
        CHECK (is_active IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CHECK (length(trim(sku)) > 0),
    CHECK (length(trim(product_name)) > 0)
);

CREATE TABLE IF NOT EXISTS Inventory (
    product_id INTEGER PRIMARY KEY,
    quantity_on_hand INTEGER NOT NULL DEFAULT 0
        CHECK (quantity_on_hand >= 0),
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (product_id)
        REFERENCES Product(product_id)
        ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS Sale (
    sale_id INTEGER PRIMARY KEY,
    sale_reference TEXT NOT NULL UNIQUE,
    sale_datetime TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    total_amount_cents INTEGER NOT NULL
        CHECK (total_amount_cents >= 0),
    status TEXT NOT NULL DEFAULT 'COMPLETED'
        CHECK (status IN ('COMPLETED')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CHECK (length(trim(sale_reference)) > 0)
);

CREATE TABLE IF NOT EXISTS SaleItem (
    sale_item_id INTEGER PRIMARY KEY,
    sale_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL
        CHECK (quantity > 0),
    unit_price_cents INTEGER NOT NULL
        CHECK (unit_price_cents >= 0),
    line_total_cents INTEGER NOT NULL
        CHECK (line_total_cents = quantity * unit_price_cents),

    FOREIGN KEY (sale_id)
        REFERENCES Sale(sale_id)
        ON DELETE RESTRICT,

    FOREIGN KEY (product_id)
        REFERENCES Product(product_id)
        ON DELETE RESTRICT,

    UNIQUE (sale_id, product_id)
);

CREATE TABLE IF NOT EXISTS StockMovement (
    movement_id INTEGER PRIMARY KEY,
    product_id INTEGER NOT NULL,
    movement_type TEXT NOT NULL
        CHECK (movement_type IN ('OPENING', 'RECEIPT', 'SALE')),
    quantity_change INTEGER NOT NULL
        CHECK (quantity_change <> 0),
    sale_item_id INTEGER UNIQUE,
    movement_datetime TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    note TEXT,

    FOREIGN KEY (product_id)
        REFERENCES Product(product_id)
        ON DELETE RESTRICT,

    FOREIGN KEY (sale_item_id)
        REFERENCES SaleItem(sale_item_id)
        ON DELETE RESTRICT,

    CHECK (
        (movement_type IN ('OPENING', 'RECEIPT')
            AND quantity_change > 0
            AND sale_item_id IS NULL)
        OR
        (movement_type = 'SALE'
            AND quantity_change < 0
            AND sale_item_id IS NOT NULL)
    )
);
