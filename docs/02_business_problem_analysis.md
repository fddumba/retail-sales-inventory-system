# Business Problem Analysis — Retail Sales & Inventory Information System

**Course:** BUS 510 — Management of Information Systems  
**Project Type:** Type 2 — Business Software Application Development  
**Business Case:** Community General Store (Hypothetical)  
**Project Lead:** Frank Ddumba  
**Version:** 0.1  
**Status:** Draft — pending requirements review and instructor guidance  
**Date:** October 26, 2026

## 1. Business Background

Community General Store is a hypothetical single-store general merchandise retailer selling household goods, toiletries, stationery, accessories, and everyday products.

For this project, the business is assumed to maintain sales and inventory information in separate spreadsheets and manual records.

This is a simulated business case. The operating problems described here are design assumptions, not verified findings from a real retailer.

## 2. Current Business Operations (AS-IS)

The assumed process is:

1. A customer purchases products at the store.
2. A cashier records the sale manually or in a sales spreadsheet.
3. A stock clerk updates the inventory record separately.
4. The manager periodically compares sales and inventory records.
5. Management prepares sales summaries and makes replenishment decisions.

Because these steps are disconnected, records may become inconsistent or outdated.

## 3. Business Problems

### BP-01: Disconnected business records
Sales and inventory records are maintained separately, making reconciliation difficult.

### BP-02: Data entry errors
Manual recording creates risks of duplicate transactions, missing information, and incorrect quantities or prices.

### BP-03: Delayed inventory updates
Stock quantities may not reflect recent sales or receipts, affecting replenishment decisions.

### BP-04: Limited management reporting
Preparing revenue and product performance reports requires manual consolidation.

### BP-05: Inadequate stock monitoring
Management may not identify products approaching replenishment thresholds promptly.

## 4. Illustrative Business Scenario

Suppose a product has 30 units in stock and a customer purchases 5 units.

If the sale is recorded but the inventory record is not updated, the inventory spreadsheet may continue to show 30 units instead of the expected 25 units.

This illustrates how disconnected procedures can create inconsistent management information.

The example is hypothetical and does not represent measured business performance.

## 5. Stakeholders and Information Needs

| Stakeholder | Information Needed | Business Purpose |
|---|---|---|
| Store owner/manager | Revenue, product performance, inventory balances, low-stock alerts | Performance monitoring and replenishment decisions |
| Cashier | Product information, selling prices, transaction details | Accurate sales recording |
| Stock clerk | Stock quantities, receipts, adjustments, movement history | Inventory maintenance |
| Student developer | Business rules, system requirements, test outcomes | Design and verify the application |
| BUS 510 instructor | Requirements, design, functional demonstration, evaluation evidence | Academic assessment |

## 6. Proposed Future Operations (TO-BE)

The proposed integrated process is:

1. An authorized user records a sale or imports structured sales data from CSV.
2. The system validates required fields, products, quantities, and transaction identifiers.
3. Accepted operational sales are stored in a relational database.
4. New operational sales update inventory as part of the same database transaction.
5. Stock receipts and authorized adjustments update inventory through documented procedures.
6. Management dashboards display sales indicators, inventory balances, and low-stock alerts.
7. Users review errors, reports, and stock movement history to support decisions.

Historical CSV imports must be distinguished from new operational sales so that previously accounted-for transactions do not deduct current inventory a second time.

## 7. Initial Business Decisions

**DD-001 — Sales entry methods:** The application will support manual sales recording and CSV import.

**DD-002 — Inventory synchronization:** Accepted operational sales will reduce available stock, with sale and stock changes committed atomically.

The following remain proposed rather than approved:

- Reject sales that exceed available stock, unless a documented exception policy is adopted.
- Prevent duplicate transaction imports and repeated stock deductions.
- Treat historical data imports separately from current stock movements.
- Use configurable low-stock thresholds for inventory alerts.

These decisions will be refined in the Software Requirements Specification.

## 8. Information System Components

| Component | Role in the Proposed System |
|---|---|
| People | Manager, cashier, stock clerk, and developer |
| Procedures | Sales entry, CSV import, stock maintenance, validation, reporting |
| Data | Products, sales transactions, inventory balances, stock movements |
| Software | Python, Streamlit, SQLite, pandas, SQL |
| Hardware | Development computer and compatible store workstation |
| Networks | Local deployment initially; network access is a later design consideration |

## 9. Business Objectives

The proposed system aims to:

1. Improve consistency of retail business information.
2. Support reliable sales entry and inventory updates.
3. Reduce manual consolidation of business records.
4. Provide accessible sales and product performance reports.
5. Identify products falling below defined stock thresholds.
6. Improve traceability of accepted transactions and inventory movements.

The actual benefits must be evaluated through system tests and demonstration scenarios.

## 10. Scope and Constraints

The initial project represents one store and a manageable number of products.

It will not initially include payment processing, multiple store locations, advanced purchasing automation, enterprise ERP functionality, or autonomous AI agents.

The original UCI Online Retail dataset does not provide complete inventory balances or stock movement histories. A separate, explicitly identified sample inventory dataset may be necessary for the new application's demonstrations.

## 11. Current Analysis Findings

The central business problem is the lack of a consistent process connecting sales recording, inventory updates, and management reporting.

The proposed system will address this through structured data entry, business-rule validation, relational storage, inventory synchronization, and management reporting.

These findings provide the initial basis for requirements engineering. They are planning assumptions for a hypothetical business rather than findings from field research.

## 12. Next Stage

Develop Software Requirements Specification v0.1, covering:

- Product management
- Manual sales recording
- CSV import and validation
- Inventory receipts and adjustments
- Sales-to-stock update rules
- Management reporting
- Data integrity and non-functional requirements
- Acceptance criteria and testing scenarios

No application code will be developed until the initial scope and requirements have been agreed.

**Document status:** Draft v0.1 — awaiting requirements review and Professor Beheshtian-Ardakani's guidance.
