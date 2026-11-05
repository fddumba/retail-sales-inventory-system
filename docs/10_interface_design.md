# Application Interface Design Specification v0.1

**Project:** Retail Sales & Inventory Information System  
**Course:** BUS 510 — Management of Information Systems  
**Institution:** University of La Verne  
**Instructor:** Professor Mehdi Beheshtian-Ardakani  
**Business Case:** Community General Store (Hypothetical)  
**Project Lead:** Frank Ddumba  
**SDLC Stage:** 3 — Logical Analysis and Design  
**Date:** November 5, 2026  
**Status:** Proposed Interface Design — Pending Review

## 1. Purpose

This document defines the proposed user interface for the Retail Sales & Inventory Information System.

It describes the navigation structure, screens, forms, user actions, validation messages, and expected system responses.

The design supports the BUS 510 functional academic prototype, rather than a fully deployed commercial system.

The interface will be developed using Streamlit and will communicate with Python business services and a SQLite database.

## 2. Intended Users

The proposed application supports three representative business roles.

| Role | Typical Activities |
|---|---|
| Cashier | Register sales, view product availability |
| Stock Clerk | Register products, record incoming stock, view balances |
| Store Manager | Review sales results, low-stock alerts and reports |

The prototype will not implement role-based login or access restrictions.

These roles describe business responsibilities, not enforced user permissions.

## 3. Navigation Structure

The application will provide six main menus:

1. Dashboard
2. Products
3. Sales
4. CSV Import
5. Inventory
6. Reports

A persistent sidebar will allow users to move between the menus.

Each screen will include a descriptive title, relevant instructions, and clear feedback after an operation.

A prototype label will distinguish the application from a production-ready retail system.

## 4. Dashboard Screen

**Purpose:** Provide management with a concise overview of sales performance and inventory status.

### Information Displayed

- Total recorded sales revenue.
- Number of completed sales.
- Number of registered products.
- Number of products at or below reorder threshold.
- Table of low-stock products.

### Proposed Layout

```text
------------------------------------------------
COMMUNITY GENERAL STORE
Dashboard
------------------------------------------------
Sales Revenue       Completed Sales
$1,250.00           42

Registered Products Low-Stock Products
68                  5
------------------------------------------------
LOW-STOCK PRODUCTS

Product       Available Qty       Threshold
Notebook      3                   5
Pen           5                   10
------------------------------------------------
```

All figures above are illustrative.

### Expected Behavior

Dashboard indicators must be calculated from stored database records.

The interface will not present hard-coded sample figures as actual operational results.

When no sales exist, the revenue and transaction indicators should display zero.

When no products are below their thresholds, the dashboard should clearly report that no low-stock products were identified.

## 5. Products Screen

**Purpose:** Register and maintain the store's product catalog.

### Product Registration Form

| Field | Input Type | Required |
|---|---|---|
| SKU | Text | Yes |
| Product Name | Text | Yes |
| Category | Text or selection | No |
| Selling Price | Decimal currency input | Yes |
| Reorder Threshold | Nonnegative whole number | Yes |
| Active Status | Checkbox | Default: Active |

### User Actions

- Add Product.
- View Products.
- Search or select a product.
- Update selected product information where supported.

### Validation Rules

- SKU cannot be blank.
- SKU must be unique.
- Product name cannot be blank.
- Selling price cannot be negative.
- Reorder threshold cannot be negative.
- Currency input must be representable in whole cents.

### Expected Feedback

Successful registration:

"Product registered successfully."

Duplicate SKU:

"This SKU already exists. Enter a unique product identifier."

Invalid price:

"Enter a valid selling price in dollars and cents."

The interface will display a table of registered products, including their current prices and status.

### Important Design Decision

Product registration creates the product and an inventory record with an initial balance of zero.

Opening inventory is established separately through the Inventory screen.

This avoids silently treating an unverified product registration quantity as received stock.

## 6. Sales Screen

**Purpose:** Record operational sales and ensure that only valid transactions affect inventory.

### Sales Entry Area

The user will:

1. Select an existing active product.
2. Enter a positive whole-number quantity.
3. Add the product to the pending sale.
4. Repeat for additional products.
5. Review the pending sale.
6. Select **Complete Sale**.

### Proposed Layout

```text
------------------------------------------------
SALES
------------------------------------------------
Product: [Select Product]
Quantity: [       ]

[Add to Sale]

PENDING SALE
------------------------------------------------
Product        Qty      Unit Price    Total
Notebook       3        $4.00         $12.00
Pen            2        $1.50          $3.00
------------------------------------------------
TOTAL                               $15.00

[Remove Item]           [Complete Sale]
------------------------------------------------
```

### User Actions

- Add product to pending sale.
- Remove a product from pending sale.
- Review quantities, prices and totals.
- Complete the sale.
- Clear an uncommitted sale.

### Validation Rules

- Product must exist and be active.
- Quantity must be a positive whole number.
- Duplicate product selections must be consolidated or rejected.
- Current stock must be sufficient for all products.
- The complete transaction must succeed or fail together.
- The final selling prices and totals must be determined by the business service using stored product prices.

### Expected System Responses

Successful sale:

"Sale completed successfully. Inventory has been updated."

Insufficient inventory:

"Sale rejected: insufficient stock for [Product]. Available: [Quantity]. Requested: [Quantity]."

Invalid quantity:

"Quantity must be greater than zero."

Empty sale:

"Add at least one product before completing the sale."

Database failure:

"Sale could not be completed. No changes were saved."

### Transaction Consistency

Pressing Complete Sale must invoke the Python Sales Service.

The Sales Service must verify stock and coordinate database operations inside an atomic transaction.

The interface must not independently deduct stock.

If any line item fails, the entire transaction must be rejected.

### Pending Sales

A pending sale is temporary interface state.

Removing or clearing an uncommitted item does not create a completed-sale void or stock movement.

Returns and completed-sale voiding are deferred from the BUS 510 prototype.

## 7. CSV Import Screen

**Purpose:** Demonstrate uploading and validating external sales records.

### Proposed Layout

```text
------------------------------------------------
CSV IMPORT
------------------------------------------------
[Choose CSV File]

[Preview File]     [Validate Records]

FILE VALIDATION SUMMARY

Records Read:
Structurally Valid:
Invalid:
------------------------------------------------
VALIDATION DETAILS

Row / Transaction    Result     Explanation
1                    Valid      -
2                    Invalid    Missing SKU
3                    Invalid    Quantity <= 0
------------------------------------------------
```

### User Actions

- Upload a CSV file.
- Preview the uploaded records.
- Run validation.
- View validation outcomes and reasons.

### Validation Considerations

- Required columns are present.
- Data types are valid.
- Quantities are positive whole numbers.
- Product identifiers are recognizable where required.
- Currency fields follow the selected format.
- Transaction grouping rules are applied where the sample template identifies transactions.

The exact CSV template will be finalized during implementation design.

### Academic Prototype Boundary

The CSV Import screen is a validation and preview demonstration.

It will not commit validated records as completed sales in the initial BUS 510 prototype.

Accordingly:

- A structurally valid record is not reported as imported.
- No inventory deduction occurs from a CSV preview.
- No sales are inserted into the database by this prototype workflow.
- Counts must be labeled as validation results, not accepted transactions.

The comprehensive operational and historical import rules remain part of the future application scope.

## 8. Inventory Screen

**Purpose:** Establish stock, record receipts, and monitor current inventory quantities.

### Information Displayed

- Product identifier.
- Product name.
- Quantity on hand.
- Reorder threshold.
- Low-stock status.

### Stock Entry Form

| Field | Input Type | Requirement |
|---|---|---|
| Product | Selection | Existing product |
| Entry Type | Selection | Opening Stock or Receipt |
| Quantity | Whole-number input | Greater than zero |
| Note | Text | Optional |

### User Actions

- View current inventory.
- Establish opening stock for products without a previously recorded opening balance or other stock activity.
- Record additional stock receipts.
- View low-stock information.

### Validation Rules

- Product must exist.
- Stock quantity must be positive.
- Opening stock may only be recorded once for each product and must not overwrite earlier stock activity.
- Subsequent stock increases must use receipts.
- A successful stock entry must create a corresponding StockMovement record.

The restriction on opening balances must be enforced in business logic, not solely by hiding an interface option.

### Expected Responses

Successful receipt:

"Stock receipt recorded successfully."

Invalid quantity:

"Enter a quantity greater than zero."

Repeated opening stock:

"Opening stock has already been established or stock activity exists. Use Stock Receipt instead."

### Low-Stock Rule

A product is flagged as low-stock when its available quantity is less than or equal to its reorder threshold.

## 9. Reports Screen

**Purpose:** Convert stored transactional data into information useful for business decisions.

### Proposed Reports

**Sales Summary**

- Total revenue.
- Completed transaction count.
- Sales by product.

**Inventory Status**

- Product.
- Quantity on hand.
- Reorder threshold.
- Low-stock status.

### Filters

Where supported, reports may allow:

- Date range selection for sales.
- Product selection.
- Report type selection.

### Expected Behavior

- Sales totals must originate from completed sales.
- Sale items must use their stored sale-time prices.
- Inventory reports must use current stock records.
- Empty datasets must be handled clearly.
- The screen must identify report periods where relevant.

Report exports and advanced analytics are outside the initial committed prototype scope.

## 10. Shared Interface Requirements

All menus will follow consistent usability principles.

### Navigation

Users must be able to move between menus without restarting the application.

### Feedback

Every database-changing operation must clearly report success or failure.

### Input Validation

The interface should prevent obvious invalid input where possible.

Business services and database constraints remain responsible for authoritative validation.

### Accessibility and Readability

- Descriptive field labels.
- Understandable validation messages.
- Readable tables.
- Consistent currency formatting.
- Clear headings.
- Avoid relying solely on color to indicate important status.

### Empty States

Screens must distinguish an empty dataset from an application error.

Examples:

"No products registered yet."

"No completed sales found for the selected period."

"No low-stock products identified."

## 11. Interface-to-Service Mapping

| Screen | Service | Database Entities |
|---|---|---|
| Dashboard | Reporting Service | Sale, SaleItem, Product, Inventory |
| Products | Product Service | Product, Inventory |
| Sales | Sales Service | Product, Inventory, Sale, SaleItem, StockMovement |
| CSV Import | Import Validation Service | Product lookup where required |
| Inventory | Inventory Service | Product, Inventory, StockMovement |
| Reports | Reporting Service | Product, Inventory, Sale, SaleItem |

Streamlit will call services rather than directly implementing business rules through screen-specific SQL.

## 12. Interface Acceptance Tests

| Test ID | User Action | Expected Result |
|---|---|---|
| UI-001 | Navigate between menus | Correct screen displayed |
| UI-002 | Register valid product | Product saved and listed |
| UI-003 | Enter duplicate SKU | Registration rejected |
| UI-004 | Create multi-item sale | Pending items and total displayed |
| UI-005 | Complete valid sale | Sale saved and stock deducted |
| UI-006 | Complete insufficient-stock sale | Whole transaction rejected |
| UI-007 | Record stock receipt | Inventory balance increases |
| UI-008 | Record opening stock twice | Second opening rejected |
| UI-009 | Upload malformed CSV | Validation errors displayed |
| UI-010 | Preview valid CSV | Preview displayed without committing sales |
| UI-011 | Open dashboard after sale | Indicators reflect persisted transaction |
| UI-012 | View inventory report | Current balances displayed |
| UI-013 | Open reports with no sales | Clear empty-state response |

Test execution results and screenshots will be captured during Stage 4 and Stage 6.

## 13. Scope and Limitations

This interface design is for a demonstration prototype.

It does not provide:

- User authentication.
- Role-based access restrictions.
- Real payment collection.
- Completed-sale voiding.
- Full returns and refunds.
- Database-committed CSV sales imports.
- Multi-store functionality.
- Commercial deployment safeguards.

Screens representing future capabilities must not falsely imply those capabilities are operational.

## 14. Design Decisions

**UI-DEC-001:** Use Streamlit for the prototype interface.

**UI-DEC-002:** Use six main navigation menus.

**UI-DEC-003:** Keep authoritative business validation in Python services.

**UI-DEC-004:** Store completed transactions in SQLite.

**UI-DEC-005:** Use clear success, failure and empty-state messages.

**UI-DEC-006:** Treat the CSV Import feature as validation and preview only.

**UI-DEC-007:** Keep pending sales separate from completed transactions.

**UI-DEC-008:** Preserve consistency between dashboard indicators, reports and stored data.

**UI-DEC-009:** Separate product registration from stock initialization.

## 15. Next Steps

After reviewing the interface design:

1. Review its consistency with the approved prototype scope and database model.
2. Finalize the Stage 3 design baseline.
3. Prepare the implementation sequence and test plan.
4. Begin Stage 4 — Actual Development.
5. Implement database and business services before connecting the complete user interface.
6. Collect screenshots and test evidence for the BUS 510 report and user's manual.

**Next milestone:** Stage 3 Design Review and Stage 4 Implementation Plan.

**Document status:** Proposed — Pending Review.
