# Database Design Specification v0.1

**Project:** Retail Sales & Inventory Information System  
**Course:** BUS 510 — Management of Information Systems  
**Business Case:** Community General Store (Hypothetical)  
**Project Lead:** Frank Ddumba  
**SDLC Stage:** 3 — Logical Analysis and Design  
**Date:** November 5, 2026  
**Status:** Proposed Database Design — Pending Review

## 1. Purpose

This document defines the proposed relational database structure for the BUS 510 Retail Sales & Inventory Information System.

The design will support product management, operational sales, inventory monitoring, stock receipts and management reporting.

The database will preserve relationships between business transactions and their effects on inventory.

The proposed database management system is SQLite.

## 2. Database Design Objectives

The database must:

1. Preserve unique product records.
2. Maintain current inventory balances.
3. Record sales and their associated line items.
4. Preserve the selling price at the time of each sale.
5. Record traceable inventory movements.
6. Prevent negative available stock.
7. Preserve transaction consistency.
8. Support repeatable management reports.
9. Avoid unnecessary duplication of business information.

## 3. Core Database Entities

The academic prototype will use five principal entities:

- Product
- Inventory
- Sale
- SaleItem
- StockMovement

### 3.1 Product

Stores the merchandise available for sale.

| Field | Data Type | Constraint / Purpose |
|---|---|---|
| product_id | INTEGER | Primary key |
| sku | TEXT | Required, unique product identifier |
| product_name | TEXT | Required |
| category | TEXT | Optional category |
| selling_price_cents | INTEGER | Required, nonnegative |
| reorder_threshold | INTEGER | Required, nonnegative |
| is_active | INTEGER | Boolean indicator, 0 or 1 |
| created_at | TEXT | Record creation timestamp |

**Business rules:**

- Each product must have a unique SKU.
- A product must have a meaningful name.
- Selling prices cannot be negative.
- Reorder thresholds cannot be negative.
- Historical sale items must not be deleted when product details change.

### 3.2 Inventory

Stores the current available quantity of each product.

| Field | Data Type | Constraint / Purpose |
|---|---|---|
| product_id | INTEGER | Primary key; foreign key to Product |
| quantity_on_hand | INTEGER | Required, nonnegative |
| updated_at | TEXT | Last stock update timestamp |

**Business rules:**

- Each product has one inventory balance record.
- Quantity on hand cannot be negative.
- Inventory changes must occur through controlled business transactions.
- Inventory balances must be updated consistently with recorded stock movements.

For the prototype, each newly registered product will receive an inventory record initialized to zero.

Opening stock will subsequently be established through a stock receipt or opening-balance operation.

### 3.3 Sale

Stores the overall transaction.

| Field | Data Type | Constraint / Purpose |
|---|---|---|
| sale_id | INTEGER | Primary key |
| sale_reference | TEXT | Required, unique transaction reference |
| sale_datetime | TEXT | Required transaction timestamp |
| total_amount_cents | INTEGER | Required, nonnegative |
| status | TEXT | Completed for committed prototype sales |
| created_at | TEXT | Record creation timestamp |

**Business rules:**

- Each committed sale must have one or more sale items.
- A completed sale cannot contain an invalid product or quantity.
- The total amount must equal the sum of the line-item amounts.
- A sale must be committed together with all its inventory deductions.
- The academic prototype records completed sales; completed-sale voiding is deferred.

Draft sale entries exist only in the interface until a complete transaction is accepted.

### 3.4 SaleItem

Stores the individual products included in each sale.

| Field | Data Type | Constraint / Purpose |
|---|---|---|
| sale_item_id | INTEGER | Primary key |
| sale_id | INTEGER | Required foreign key to Sale |
| product_id | INTEGER | Required foreign key to Product |
| quantity | INTEGER | Required, greater than zero |
| unit_price_cents | INTEGER | Required, nonnegative |
| line_total_cents | INTEGER | Required, nonnegative |

**Business rules:**

- Each sale item belongs to one sale.
- Each sale item references an existing product.
- Quantity must be greater than zero.
- Line total equals quantity multiplied by unit selling price.
- The price at the time of sale must be preserved, even if the product's current price changes later.
- The same product should appear only once per sale; duplicate entries should be consolidated or rejected before saving.

### 3.5 StockMovement

Records changes in inventory.

| Field | Data Type | Constraint / Purpose |
|---|---|---|
| movement_id | INTEGER | Primary key |
| product_id | INTEGER | Required foreign key to Product |
| movement_type | TEXT | OPENING, RECEIPT or SALE |
| quantity_change | INTEGER | Signed, nonzero integer |
| sale_item_id | INTEGER | Nullable foreign key to SaleItem |
| movement_datetime | TEXT | Required timestamp |
| note | TEXT | Optional explanatory description |

**Business rules:**

- Opening balances and receipts increase available stock.
- Sales deductions decrease available stock.
- A stock movement caused by a sale must reference the associated sale item.
- A movement for an opening balance or receipt must not reference a sale item.
- Each completed sale item must have exactly one corresponding sales deduction movement.
- A movement must not have a zero quantity change.
- Movements are recorded in the same database transaction as their associated inventory changes.

Movement signs:

| Movement Type | Quantity Change |
|---|---|
| OPENING | Positive |
| RECEIPT | Positive |
| SALE | Negative |

The database schema should enforce allowed movement types and their corresponding signs. Transaction-dependent relationships may also require business-service validation and automated tests.

## 4. Entity Relationships

| Relationship | Cardinality |
|---|---|
| Product → Inventory | One-to-one |
| Product → SaleItem | One-to-many |
| Sale → SaleItem | One-to-many |
| Product → StockMovement | One-to-many |
| SaleItem → StockMovement | One-to-one for a completed prototype sale item |

Every Product has one Inventory record after successful product registration.

Every completed Sale contains at least one SaleItem.

Each SaleItem references one Product.

Each StockMovement belongs to one Product. For a SALE movement, it additionally references its SaleItem.

The one-to-one relationship between SaleItem and a SALE StockMovement will be enforced through a unique applicable reference and transaction-level service rules.

## 5. Primary Keys and Foreign Keys

Primary keys uniquely identify database rows.

Foreign keys connect records and support referential integrity.

Examples:

- Inventory.product_id references Product.product_id.
- SaleItem.sale_id references Sale.sale_id.
- SaleItem.product_id references Product.product_id.
- StockMovement.product_id references Product.product_id.
- StockMovement.sale_item_id references SaleItem.sale_item_id when applicable.

SQLite foreign-key enforcement must be enabled for each connection.

Product, sales and movement records should not be deleted in a way that destroys required historical relationships.

## 6. Inventory Consistency Model

For the academic prototype, Inventory.quantity_on_hand is the current operational balance.

StockMovement is the audit history of changes to that balance.

An important consistency relationship is:

**Current Stock = Opening Stock + Receipts − Sales Deductions**

For every product, the current balance should also agree with the cumulative sum of its committed stock movements.

Stock movements must not be applied again when reports read the existing Inventory balance.

All inventory-changing operations must update the current balance and create the corresponding movement record within the same database transaction.

## 7. Sales Transaction Integrity

A completed sale must be atomic.

### Required Workflow

1. Collect sale items.
2. Validate identifiers and quantities.
3. Combine or reject duplicate product entries.
4. Begin a database write transaction.
5. Retrieve current product prices and available inventory.
6. Confirm sufficient stock exists for every item.
7. Calculate line totals and the sale total.
8. Create the Sale record.
9. Create each SaleItem record.
10. Decrease inventory using guarded updates.
11. Create the corresponding SALE StockMovement records.
12. Commit the complete transaction.

If any validation or database operation fails, the complete transaction must roll back.

No partial sale, partial inventory deduction or unmatched movement may remain.

The implementation should begin a write transaction before inventory checks and use database-enforced nonnegative stock constraints or guarded stock updates to prevent inconsistent stock deductions.

## 8. Example Transaction

A customer purchases:

| Product | Quantity | Unit Price | Line Total |
|---|---:|---:|---:|
| Notebook | 3 | $4.00 | $12.00 |
| Pen | 2 | $1.50 | $3.00 |
| **Total** | **5** | | **$15.00** |

Suppose the initial inventory is:

| Product | Initial Stock |
|---|---:|
| Notebook | 30 |
| Pen | 20 |

After a successful sale:

| Product | Updated Stock |
|---|---:|
| Notebook | 27 |
| Pen | 18 |

The database must store:

- One Sale record.
- Two SaleItem records.
- Two sales-related StockMovement records.
- Updated Inventory records for both products.

The Sale record must report a total of 1,500 cents.

If only one pen was available before the sale, the entire transaction would be rejected and both stock balances would remain unchanged.

## 9. Monetary Data Representation

Monetary values will be stored as integer cents.

Examples:

- $4.00 becomes 400.
- $1.50 becomes 150.
- $15.00 becomes 1500.

This approach avoids floating-point rounding errors in the prototype.

Prices are assumed to be denominated in US dollars.

Sales tax, discounts, refunds and payment processing are outside the initial academic prototype scope unless separately approved.

## 10. Database Constraints

The detailed SQL schema will enforce, where applicable:

- Primary-key uniqueness.
- Foreign-key validity.
- Unique SKUs.
- Unique sale references.
- Nonnegative inventory.
- Positive sale quantities.
- Nonnegative product prices.
- Valid transaction statuses.
- Valid movement types and directions.
- Unique product entries within individual sales.
- Unique sale-item references for SALE stock movements.

Rules spanning several tables, such as requiring each completed sale to contain items and matching stock deductions, must additionally be enforced through controlled transactions and tests.

## 11. Normalization Principles

The proposed structure is intended to reduce unnecessary duplication.

Product details reside in the Product table.

Sale details reside in Sale.

Individual transaction lines reside in SaleItem.

Current stock resides in Inventory.

Inventory changes are recorded in StockMovement.

SaleItem stores the unit price at the time of sale intentionally. This is historical transaction information, not an unnecessary duplication of the product's current price.

The detailed schema will be reviewed for appropriate normalization and integrity before implementation.

## 12. Reporting Queries

The database must support:

- Total revenue from completed sales.
- Number of completed sales.
- Sales quantities by product.
- Current stock by product.
- Products at or below reorder threshold.
- Stock receipts and deductions.

Reports should use stored records and consistent calculation rules.

An appropriate dashboard must not rely on manually entered or hard-coded sales totals.

## 13. Sample Data and Testing

The project will use synthetic products and transactions.

Planned database verification includes:

| Test | Expected Outcome |
|---|---|
| Register a valid product | Product and zero-balance inventory records created |
| Register an existing SKU | Rejected |
| Establish opening stock | Inventory and movement records updated |
| Record a valid sale | Sale, items, deductions and movements committed |
| Sell more than available | Entire sale rejected |
| Record multiple sale items with one invalid item | Entire sale rejected |
| Record a stock receipt | Stock balance increases |
| Change a product price | Historical sale prices remain unchanged |
| Calculate low-stock status | Stored balances and thresholds correctly compared |
| Attempt an invalid foreign-key reference | Rejected |

The test evidence will be recorded after implementation.

## 14. Deferred Database Capabilities

The initial prototype does not implement the complete data structures needed for:

- Sales returns.
- Completed-sale voids.
- Damaged-stock disposition.
- Historical sales import reconciliation.
- Advanced adjustment authorization.
- Multi-store inventory.
- Customer accounts.
- Multi-user authentication.
- Payment processing.

These capabilities may require new entities, attributes and constraints in future versions.

## 15. Design Decisions

**DB-001:** Use SQLite for the academic prototype.

**DB-002:** Maintain five principal business entities.

**DB-003:** Store current inventory separately from its movement history.

**DB-004:** Apply stock changes through atomic database transactions.

**DB-005:** Store money in integer cents.

**DB-006:** Preserve sale-time prices in SaleItem.

**DB-007:** Reject insufficient-stock sales in full.

**DB-008:** Enable SQLite foreign-key enforcement.

**DB-009:** Use synthetic demonstration data.

**DB-010:** Preserve historical sales and stock movement records rather than deleting completed transactions.

## 16. Next Deliverable

Following review and approval of this logical database design, the next step will be application interface design.

The interface design should define:

1. Navigation structure.
2. Dashboard layout.
3. Product registration screen.
4. Sales entry screen.
5. Inventory receipt screen.
6. CSV validation screen.
7. Reporting screen.
8. Validation messages and user interactions.

**Next document:** `10_interface_design.md`

**Database design status:** Proposed for review before SQL schema implementation.
