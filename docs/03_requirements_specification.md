# Software Requirements Specification (SRS) v0.1

**Project:** Retail Sales & Inventory Information System  
**Course:** BUS 510 — Management of Information Systems  
**Project Type:** Type 2 — Business Software Application Development  
**Business Case:** Community General Store (Hypothetical)  
**Project Lead:** Frank Ddumba  
**Date:** October 26, 2026  
**Status:** Draft — pending requirements review and instructor guidance

## 1. Introduction

### 1.1 Purpose

This document specifies the initial functional requirements, non-functional requirements, and business rules for the proposed Retail Sales & Inventory Information System.

It provides a baseline for system design, implementation, testing, and evaluation.

### 1.2 Business Context

Community General Store is a hypothetical single-store general merchandise retailer.

The business is assumed to maintain sales and inventory information through disconnected spreadsheets and manual processes, creating risks of inaccurate records, delayed stock updates, and inefficient management reporting.

The proposed application will integrate sales recording, inventory monitoring, data validation, relational storage, and management reporting.

### 1.3 Project Scope

The Minimum Viable Product (MVP) will support:

- Product management.
- Manual sales transaction recording.
- CSV sales data import.
- Inventory receipts and adjustments.
- Automatic stock deduction for accepted operational sales.
- Validation and duplicate prevention.
- Relational database storage.
- Sales dashboards and inventory alerts.
- Basic reporting and exports.

Advanced AI, payment processing, multi-store operations, and enterprise resource planning are outside the initial scope.

## 2. System Users

| User | Primary Responsibility |
|---|---|
| Store manager | Monitor sales, review inventory, and make business decisions |
| Cashier | Record sales transactions |
| Stock clerk | Maintain inventory receipts and adjustments |
| Business owner | Review business performance and reports |

These are conceptual business roles. Implementing individual login accounts and role-based access controls is not yet an approved MVP requirement.

## 3. Functional Requirements

### 3.1 Product Management

**FR-001 — Create Product Records**

The system shall allow a user to register a product with a unique product identifier, description, selling price, and reorder threshold.

Acceptance criterion: A valid product can be saved and retrieved.

**FR-002 — Maintain Product Information**

The system shall allow correction or updating of product descriptions, prices, and reorder thresholds.

Acceptance criterion: An authorized operation can update the selected product without changing unrelated records.

**FR-003 — Prevent Duplicate Product Identifiers**

The system shall reject the registration of two different product records using the same unique product identifier.

Acceptance criterion: The second registration is rejected and the original record remains unchanged.

### 3.2 Sales Recording

**FR-004 — Record Manual Sales**

The system shall allow a user to record a sale containing a transaction identifier, date, one or more products, quantities, and applicable unit prices.

Acceptance criterion: A valid sale is stored with its line items and calculated totals.

**FR-005 — Validate Sales Entries**

The system shall validate product references, quantities, prices, and mandatory transaction information before accepting a sale.

Acceptance criterion: Invalid entries produce an understandable error and are not committed.

**FR-006 — Reject Insufficient-Stock Sales**

The system shall reject a sale if the requested quantity of any product exceeds the available stock.

Acceptance criterion: If available stock is 5 units and the requested quantity is 8, the transaction is rejected, the user receives an insufficient-stock message, and no sale or inventory deduction is recorded.

**FR-007 — Update Stock for Accepted Sales**

The system shall automatically deduct product quantities when a new operational sale is successfully recorded.

Acceptance criterion: If available stock is 30 units and 5 units are sold, the resulting available stock is 25 units.

**FR-008 — Preserve Transaction Consistency**

The recording of a sale and its associated inventory deductions shall occur within a single database transaction.

Acceptance criterion: If any required sale or stock update fails, all changes associated with that sale are rolled back.

### 3.3 CSV Data Import

**FR-009 — Import and Preview CSV Sales Records**

The system shall allow users to upload structured sales CSV files, validate their contents, and preview proposed processing results before committing data.

Acceptance criterion: A user can view accepted candidates, invalid transactions, and duplicates before confirming an import.

**FR-010 — Transaction-Level Validation**

The system shall validate every line item belonging to an imported sale, including required fields, product references, quantities, prices, stock availability where applicable, and transaction identifiers.

Acceptance criterion: A transaction containing an invalid line item is rejected in full with a clear reason. No portion of that transaction is saved.

**FR-011 — Partial Batch Acceptance and Atomic Processing**

The system shall allow a CSV batch to contain both accepted and rejected transactions. Each accepted transaction shall be processed atomically, including any corresponding inventory changes.

Acceptance criterion: Valid transactions are saved, invalid transactions are rejected in full, and failures do not leave partial sale or inventory records.

**FR-012 — Duplicate Import Protection**

The system shall identify previously accepted transaction identifiers and avoid processing them again.

Acceptance criterion: Re-importing a previously accepted sale creates no duplicate record and causes no additional stock deduction.

**FR-023 — Historical and Operational Import Separation**

The system shall distinguish historical sales imports from new operational sales imports.

Acceptance criterion: Historical imports support reporting without deducting current stock. Accepted operational imports apply stock deductions according to the approved sales rules.

**FR-024 — CSV Import Results and Error Reporting**

The system shall provide a post-import summary of accepted, rejected, and duplicate-skipped transactions, with reasons for rejections.

Acceptance criterion: The user can identify which transactions were processed and which require correction or investigation.

**FR-025 — Import Confirmation**

The system shall require user confirmation after the validation preview and before committing accepted transactions.

Acceptance criterion: Closing or cancelling the preview without confirmation does not create sales or inventory changes.

**Approved Decision DD-003:** CSV imports use transaction-level validation and partial batch acceptance. Each accepted transaction is atomic; duplicate processing is prevented; historical imports are separated from operational imports; and the system reports rejected transactions with reasons.

**Implementation design pending:** The precise CSV template, ordering of stock-sensitive transactions, and handling of concurrent inventory updates will be specified during detailed requirements and architecture review.



### 3.4 Inventory Management

**FR-013 — Record Opening Inventory**

The system shall support establishing an initial stock quantity for each product.

Acceptance criterion: An opening balance can be saved and retrieved.

**FR-014 — Record Stock Receipts**

The system shall allow recording quantities of products received into inventory.

Acceptance criterion: Receipt of 10 units increases the available stock balance by 10 units.

**FR-015 — Record Stock Adjustments**

The system shall support documented inventory corrections, including a reason for each adjustment.

Acceptance criterion: An accepted adjustment changes the balance and leaves a traceable movement record.

**FR-016 — Display Available Stock**

The system shall display current recorded inventory quantities by product.

Acceptance criterion: Displayed balances match recorded opening balances and accepted stock movements.

**FR-017 — Generate Low-Stock Alerts**

The system shall identify products whose available stock is at or below their configured reorder threshold.

Acceptance criterion: A product with 5 available units and a reorder threshold of 6 appears in the low-stock list.

### 3.5 Management Reporting

**FR-018 — Sales Performance Dashboard**

The system shall present core sales indicators, including revenue, transaction counts, and quantities sold.

Acceptance criterion: Dashboard values agree with calculations from stored sales records.

**FR-019 — Product Performance Reports**

The system shall provide product-level sales summaries.

Acceptance criterion: A user can identify products by sales quantities and revenue.

**FR-020 — Inventory Status Reports**

The system shall display inventory balances and low-stock products.

Acceptance criterion: Reports accurately reflect the stored inventory records.

**FR-021 — Report Filtering**

The system shall support relevant reporting filters, including sales dates and product selections.

Acceptance criterion: Selecting a reporting period changes the displayed results appropriately.

**FR-022 — Data Export**

The system shall support exporting selected reports to CSV.

Acceptance criterion: An exported report contains the same underlying results as the selected application report.

## 4. Business Rules

**BR-001 — Insufficient Stock (Approved)**

A new operational sale must be rejected when the requested quantity exceeds available stock. The system must not permit a negative stock balance through ordinary sales.

**BR-002 — Stock Deduction (Approved)**

Accepted new operational sales reduce recorded inventory.

**BR-003 — Transaction Atomicity (Approved in Principle)**

A sale and all corresponding stock changes must succeed or fail together.

**BR-004 — Duplicate Protection (Approved under DD-003)**

Previously accepted sales shall not be processed again. Duplicate submissions must not create additional sales or inventory movements.

**BR-005 — Historical Import Separation (Approved under DD-003)**

Historical sales imports shall not automatically deduct current inventory balances.

**BR-006 — Quantity and Price Validation (Proposed)**

Sales quantities must be positive, and selling prices must satisfy the defined pricing rules.

**BR-007 — Reorder Thresholds (Proposed)**

Products at or below the configured reorder threshold must be flagged for management attention.

**BR-008 — Inventory Adjustment Traceability (Proposed)**

Inventory adjustments must record the reason and supporting movement details.

**BR-009 — Partial Batch Acceptance (Approved under DD-003)**

The system shall process valid complete transactions from a CSV batch while rejecting invalid transactions in full. Accepted operational transactions and associated stock updates must be committed atomically. Rejected transactions must produce understandable reasons.


## 5. Non-Functional Requirements

**NFR-001 — Data Integrity**

The relational database shall enforce appropriate primary keys, foreign keys, and constraints to prevent invalid relationships.

**NFR-002 — Reliability**

Failed transactions shall not leave partially recorded sales or inconsistent inventory changes.

**NFR-003 — Usability**

The application shall provide understandable forms, field labels, validation feedback, and navigation for the intended business users.

**NFR-004 — Maintainability**

Application logic shall be organized into reusable, testable Python modules, separating the interface, business rules, and database operations.

**NFR-005 — Security**

The system shall validate user inputs and use parameterized database queries. Sensitive operational functions shall have documented usage restrictions. Full user authentication is subject to scope approval.

**NFR-006 — Performance**

The application should respond adequately for the agreed single-store demonstration dataset. Quantitative performance targets will be established after the test dataset and operating environment are defined.

**NFR-007 — Testability**

Critical business rules and calculations shall have automated or documented repeatable tests.

**NFR-008 — Recoverability**

The project shall document how the demonstration database can be backed up and restored without silently losing or duplicating records.

**NFR-009 — Reproducibility**

A reviewer shall be able to install the required dependencies, initialize the database, load sample data, and run the application using documented instructions.

## 6. Initial Data Requirements

The conceptual system will require data entities for:

- Products.
- Sales transactions.
- Sales line items.
- Inventory balances.
- Inventory movements.
- Import tracking or identifiers.

The final database tables and relationships will be determined during system design.

Inventory balances must be reconciled with opening stock and stock movements, rather than treated as independent, unrelated figures.

## 7. Primary Acceptance Test Scenarios

| Test ID | Scenario | Expected Result |
|---|---|---|
| AT-001 | Register valid product | Product saved |
| AT-002 | Register duplicate product ID | Duplicate rejected |
| AT-003 | Record sale of 5 units from stock of 30 | Stock becomes 25 |
| AT-004 | Attempt sale of 8 units from stock of 5 | Sale rejected; stock remains 5 |
| AT-005 | Import valid sales CSV | Valid transactions processed according to import policy |
| AT-006 | Import previously accepted transaction | No duplicate transaction or stock deduction |
| AT-007 | Import historical sales | Reporting data updated; current stock unchanged |
| AT-008 | Receive 10 stock units | Inventory increases by 10 |
| AT-009 | Product falls below reorder threshold | Low-stock alert displayed |
| AT-010 | Force an error during multi-item sale | Entire sale and its stock changes rolled back |
| AT-011 | Calculate monthly revenue | Matches independently checked expected result |
| AT-012 | Export selected report | Output matches report data |

## 8. Implementation Constraints and Assumptions

- One hypothetical general merchandise store.
- Initially a local application.
- Python, Streamlit, SQLite, pandas, and pytest are the proposed technology stack.
- Project implementation will be independent of the earlier Retail AI Analytics Lab codebase.
- Sample inventory information will be explicitly identified as illustrative unless a suitable real dataset is provided.
- Instructor-specific requirements and deadlines have not yet been confirmed.
- No application code will be developed until the requirements baseline has been reviewed.

## 9. Open Requirements Questions

The following need additional decisions before implementation:

1. Will a CSV file be accepted completely or partially when some rows are invalid?
2. How will users record sales returns, refunds, and voided transactions?
3. Should editing or deleting completed sales be prohibited in favor of reversal transactions?
4. Should a user login system be included in the MVP?
5. What pricing and currency conventions will be used?
6. What constitutes the agreed demonstration dataset and performance target?
7. Which academic deliverables will Professor Beheshtian-Ardakani require?

## 10. Requirements Approval

**Version 0.1 — Draft.**

The insufficient-stock rejection rule is confirmed. The remaining requirements form the proposed implementation baseline and are subject to review, feasibility assessment, and instructor guidance.

The next SDLC activity is requirements review, business process modeling, and conceptual system architecture. Coding remains on hold.
