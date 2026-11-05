# System Architecture Design v0.1

**Project:** Retail Sales & Inventory Information System  
**Course:** BUS 510 — Management of Information Systems  
**Institution:** University of La Verne  
**Business Case:** Community General Store (Hypothetical)  
**SDLC Stage:** 3 — Logical Analysis and Design  
**Date:** November 5, 2026  
**Status:** Proposed Architecture — Pending Review

## 1. Purpose

This document defines the proposed architecture of the Retail Sales & Inventory Information System.

It describes the principal software components, their responsibilities, the movement of information between components, and the controls required to preserve business data integrity.

The design supports the approved BUS 510 functional prototype rather than a full commercial deployment.

## 2. Architectural Approach

The application will use a three-layer architecture:

1. Presentation layer.
2. Business logic layer.
3. Data storage layer.

The layers will have distinct responsibilities to support maintainability, testing, and future enhancement.

The prototype will run as a locally hosted Streamlit application accessed through a web browser.

## 3. Presentation Layer

**Technology:** Streamlit

The presentation layer will provide six main menus.

| Menu | Primary Responsibility |
|---|---|
| Dashboard | Display sales indicators and inventory alerts |
| Products | Register, retrieve and update product information |
| Sales | Record sales and communicate transaction results |
| CSV Import | Upload, preview and validate CSV data |
| Inventory | Display stock, record receipts and monitor thresholds |
| Reports | Generate sales and inventory summaries |

The interface will collect input, display information, and communicate validation results.

It will not independently decide whether a sale is valid or directly update inventory balances.

## 4. Business Logic Layer

**Technology:** Python

This layer implements the business rules and coordinates database transactions.

### Product Service

Responsibilities:

- Validate product identifiers.
- Validate selling prices and thresholds.
- Create and retrieve products.
- Prevent duplicate product identifiers.
- Process permitted product updates.

### Sales Service

Responsibilities:

- Validate sale quantities and product references.
- Calculate sale totals.
- Verify current inventory availability.
- Reject invalid or insufficient-stock sales.
- Coordinate atomic sale and inventory updates.

### Inventory Service

Responsibilities:

- Establish opening inventory.
- Record stock receipts.
- Retrieve current stock balances.
- Identify products with low inventory.
- Maintain traceable inventory movements.

### Import Validation Service

Responsibilities:

- Read uploaded CSV files.
- Validate required columns and field formats.
- Identify malformed or inconsistent records.
- Provide a preview and validation summary.

The academic prototype will not treat CSV preview as a committed operational import.

### Reporting Service

Responsibilities:

- Calculate revenue and transaction counts.
- Summarize sales by product.
- Retrieve inventory information.
- Identify products at or below reorder thresholds.

## 5. Data Storage Layer

**Technology:** SQLite

The database will preserve product, sales, and inventory information between application sessions.

The following entities are proposed.

| Entity | Main Purpose |
|---|---|
| Product | Product identifier, description, price and reorder threshold |
| Inventory | Current available stock for each product |
| Sale | Transaction identifier, date/time and total |
| SaleItem | Individual products and quantities within each sale |
| StockMovement | Traceable receipts, opening balances and sales deductions |

This initial entity list will be refined in the database design document.

### Data Integrity Principles

- Each product must have a unique identifier.
- Quantities must comply with defined validation rules.
- Current available stock must not become negative.
- Sale items must reference existing products.
- Accepted sales must have consistent sale records and inventory movements.
- Completed sales must be committed atomically.
- Monetary calculations should use an exact monetary representation, such as integer cents, rather than floating-point arithmetic.
- Database relationships and constraints must be enforced.

For the prototype, the Inventory table will hold the current stock balance. StockMovement will preserve the history of changes.

Stock movements will not be applied a second time when reading current stock.

## 6. Core Sales Transaction

A valid sale will follow this process:

1. The cashier selects products and quantities.
2. Streamlit passes the request to the Sales Service.
3. The Sales Service validates the supplied quantities and product identifiers.
4. A database write transaction begins.
5. Current stock availability is checked within the transaction.
6. If any item is invalid or insufficient, the entire transaction is rejected.
7. If all items are valid, the system records the sale and its line items.
8. The system deducts the corresponding inventory quantities and records stock movements.
9. The database transaction commits.
10. Streamlit displays confirmation and the updated result.

If any database operation fails, the transaction must roll back without leaving a partially recorded sale.

The implementation must also protect against stock changing between validation and update.

## 7. Inventory Transaction Rules

Inventory changes must be controlled.

### Opening Inventory

The initial stock quantity is recorded when a product's inventory record is initialized.

### Stock Receipts

A valid receipt increases available stock and creates a corresponding stock movement record.

### Sales Deductions

An accepted operational sale reduces available stock and creates a corresponding stock movement record.

### Low-Stock Alerts

A product is considered low-stock when:

**Available quantity ≤ Reorder threshold**

Returns, voids, and advanced adjustments are deferred from the committed academic prototype scope.

## 8. CSV Import Design

The CSV Import menu will demonstrate file input and validation.

The workflow is:

1. Upload a CSV file.
2. Check the required file structure.
3. Parse the records.
4. Validate selected fields and transaction structure.
5. Display valid and invalid records.
6. Present validation counts and error explanations.

These counts describe validation results, not transactions saved to the database.

The future full import workflow must preserve earlier decisions concerning transaction-level acceptance, duplicate detection, historical versus operational sales, and atomic inventory updates.

## 9. Reporting Architecture

Dashboard and reporting information must originate from stored application records.

### Dashboard

Proposed indicators include:

- Total sales revenue.
- Number of completed sales.
- Products with low stock.
- Selected inventory statistics.

### Reports

Proposed reporting outputs include:

- Sales summary.
- Sales by product.
- Current inventory status.
- Low-stock report.

The system should calculate these results consistently from the underlying records rather than displaying unrelated hard-coded values.

## 10. Proposed Software Structure

The following is an initial organizational proposal, not a finalized directory structure.

```text
retail-sales-inventory-system/
├── app.py
├── pages/
│   ├── dashboard.py
│   ├── products.py
│   ├── sales.py
│   ├── csv_import.py
│   ├── inventory.py
│   └── reports.py
├── services/
│   ├── product_service.py
│   ├── sales_service.py
│   ├── inventory_service.py
│   ├── import_service.py
│   └── reporting_service.py
├── database/
│   ├── connection.py
│   ├── schema.sql
│   └── repository.py
├── tests/
├── sample_data/
├── docs/
├── requirements.txt
├── .gitignore
└── README.md
```

The precise implementation structure may change following detailed design.

Local database files containing demonstration transactions should not be accidentally committed when they are intended to remain runtime artifacts.

## 11. Security and Operational Boundaries

The BUS 510 prototype will:

- Use synthetic business information.
- Avoid real customer payment credentials.
- Validate user inputs.
- Use parameterized SQL queries.
- Enforce database constraints and transaction integrity.
- Document startup and shutdown procedures.
- Maintain an appropriate `.gitignore` file.

The prototype will not claim to offer production-grade authentication, payment security, multi-user concurrency, or commercial compliance.

## 12. Design Tradeoffs

### Why Streamlit?

Streamlit supports rapid development of interactive Python applications and is suitable for demonstrating business processes and reporting.

A more specialized commercial user interface could offer additional flexibility but would increase the project's development scope.

### Why SQLite?

SQLite supports relational storage and transactional consistency without requiring a separately managed database server.

It is appropriate for a local, small-scale demonstration.

A production application with substantial concurrent activity may require another database architecture.

### Why Separate Business Logic?

Keeping business rules outside the interface enables independent testing and reduces the risk that different screens implement inconsistent calculations or validations.

## 13. Architectural Verification

The design will be considered successfully demonstrated when:

1. Product information persists in SQLite.
2. Sales use stored product and inventory information.
3. A valid sale updates all relevant records.
4. An invalid multi-item sale changes none of them.
5. Stock receipts increase stored balances.
6. Dashboard and report figures reflect stored transactions.
7. CSV validation provides understandable results without falsely reporting uncommitted records as imported.

These are planned acceptance criteria, not completed test results.

## 14. Limitations

The proposed architecture is designed for an academic prototype.

It does not yet include:

- Production hosting.
- Full multi-user authentication.
- Real payment processing.
- Complete returns and voids.
- Operational CSV import reconciliation.
- High-availability infrastructure.
- Real-world user acceptance evaluation.

## 15. Next Design Deliverable

The next document will define the relational database model, including:

- Entities and attributes.
- Primary and foreign keys.
- Relationships and cardinalities.
- Database constraints.
- Sales transaction integrity.
- Inventory movement recording.

**Next document:** `09_database_design.md`

**Architecture status:** Proposed for review before implementation.
