# Business Process Modeling v0.1

**Project:** Retail Sales & Inventory Information System  
**Course:** BUS 510 — Management of Information Systems  
**Business Case:** Community General Store (Hypothetical)  
**Date:** October 26, 2026  
**Status:** Draft — pending process review and instructor guidance

## 1. Purpose

This document describes the assumed current business operations (AS-IS) and proposed system-supported operations (TO-BE) for the Retail Sales & Inventory Information System.

The objective is to identify users, activities, decision points, data movements, exception handling, and business controls before implementation begins.

## 2. Business Participants

| Participant | Responsibility |
|---|---|
| Cashier | Records sales and corrects invalid sale entries |
| Stock Clerk | Records stock receipts and inventory adjustments |
| Store Manager | Reviews sales, inventory status, and management reports |
| Information System | Validates, stores, processes, and reports business information |

These represent business responsibilities, not yet implemented software access permissions.

## 3. AS-IS: Existing Business Process

The hypothetical store is assumed to operate as follows:

1. A cashier records customer purchases in a sales spreadsheet.
2. A stock clerk maintains separate inventory records.
3. Sales and inventory updates may occur at different times.
4. The manager periodically reconciles information.
5. Reports are manually assembled from available records.
6. Replenishment decisions depend on manually reviewed stock information.

Potential consequences include inconsistent stock balances, duplicate records, delayed reporting, and missed low-stock conditions.

These are hypothetical operating assumptions rather than observed findings from a real retailer.

## 4. TO-BE Process BP-01: Manual Sales Recording

**Primary actor:** Cashier  
**Trigger:** Customer wishes to purchase products  
**Preconditions:** Products exist and opening inventory has been established

### Process Steps

1. Cashier selects one or more products.
2. Cashier enters the requested quantities.
3. System retrieves product information and selling prices.
4. System checks required fields and validates quantities.
5. System checks available inventory for every product.
6. If any requested quantity exceeds available stock, the entire sale is rejected.
7. The system displays the reason for rejection without changing stored sales or inventory records.
8. Cashier may correct quantities and resubmit.
9. If every line passes validation and sufficient stock remains at commit time, the system saves the complete sale and all inventory deductions in one database transaction.
10. System displays the accepted sale and updated stock information.

### Decision Rules

**BR-001:** Reject a sale when requested quantities exceed available stock.

**BR-010:** A multi-product sale must succeed or fail as one complete transaction.

### Expected Outcome

An accepted sale has complete transaction details, corresponding stock movements, and consistent inventory balances.

A rejected sale produces no committed sale or stock changes.

## 5. TO-BE Process BP-02: CSV Sales Import

**Primary actor:** Authorized data-entry user  
**Trigger:** Sales data is available in the agreed CSV format

### Process Steps

1. User selects a CSV file.
2. User identifies whether the import contains historical or operational sales.
3. System checks the file structure and required columns.
4. System groups rows by transaction identifier.
5. System validates the complete contents of each transaction.
6. System identifies duplicates and invalid transactions.
7. System displays a preview of proposed accepted, rejected, and skipped transactions.
8. User confirms or cancels the proposed import.
9. If cancelled, no transactions are committed.
10. On confirmation, eligible complete transactions are processed in a documented deterministic order.
11. Each accepted transaction is committed atomically.
12. For operational transactions, applicable inventory deductions are recorded.
13. Historical imports do not deduct current inventory.
14. Transactions failing validation or stock checks are rejected without partial changes.
15. System presents accepted, rejected, and skipped counts with reasons.

### Decision Rules

**DD-003:** Valid complete transactions may be accepted from a partially invalid CSV file.

**BR-010:** A transaction containing an invalid line item is rejected as a whole.

**Duplicate protection:** Previously accepted transactions must not be inserted or applied again.

### Expected Outcome

The resulting database contains only accepted transactions. The import results clearly distinguish successful, rejected, and duplicate-skipped transactions.

The precise operational import ordering and conflict-resolution policy remain to be finalized.

## 6. TO-BE Process BP-03: Stock Receipts

**Primary actor:** Stock Clerk  
**Trigger:** New products are received

### Process Steps

1. Stock clerk selects a product.
2. Stock clerk enters the quantity received and relevant receipt details.
3. System validates the product and positive receipt quantity.
4. System records the accepted stock movement.
5. System increases the recorded available stock quantity.
6. System displays the updated inventory balance.

### Expected Outcome

The receipt and resulting stock increase are stored consistently and traceably.

## 7. TO-BE Process BP-04: Inventory Adjustments

**Primary actor:** Stock Clerk or authorized manager  
**Trigger:** A discrepancy or stock correction is identified

### Process Steps

1. User selects the affected product.
2. User enters the adjustment quantity and reason.
3. System validates the entry.
4. System checks that the adjustment does not violate approved inventory rules.
5. System records the adjustment and corresponding balance change.
6. System preserves the adjustment reason for review.

### Expected Outcome

Inventory corrections are traceable rather than silently overwriting earlier stock information.

## 8. TO-BE Process BP-05: Inventory Monitoring

**Primary actor:** Store Manager  
**Trigger:** Manager opens the inventory dashboard

### Process Steps

1. System retrieves current recorded inventory balances.
2. System compares each product's stock with its reorder threshold.
3. Products at or below the threshold are identified.
4. Manager reviews low-stock products.
5. Manager decides whether replenishment or further investigation is required.

### Expected Outcome

The manager receives a timely view of stock conditions to support replenishment decisions.

Automatic purchasing is outside the MVP scope.

## 9. TO-BE Process BP-06: Management Reporting

**Primary actor:** Store Manager or Business Owner  
**Trigger:** User requests a performance report

### Process Steps

1. User opens the reporting dashboard.
2. User selects the required reporting period or product filter.
3. System retrieves stored transactions and applicable business data.
4. System calculates revenue, transaction totals, sales quantities, and product performance.
5. System displays the requested charts and tables.
6. User may export the resulting report.

### Expected Outcome

Business reports can be generated using consistent stored information and defined KPI calculations.

## 10. Process Controls

The proposed system will apply the following controls:

- Validation before accepting transactions.
- Rejection of sales exceeding available stock.
- Atomic processing of complete sales.
- Duplicate transaction detection.
- Confirmation before committing CSV imports.
- Separation of historical and operational imports.
- Traceable inventory receipts and adjustments.
- Clear user-facing errors.
- Defined report calculation rules.

## 11. Exception Handling

| Exception | Expected Handling |
|---|---|
| Unknown product | Reject affected transaction |
| Invalid quantity | Reject affected transaction |
| Insufficient stock | Reject entire transaction |
| Duplicate sales identifier | Skip or reject without duplicate effects |
| Invalid CSV structure | Reject file before transaction processing |
| Invalid transaction within otherwise valid CSV | Reject affected transaction; eligible others may proceed |
| Database failure during a sale | Roll back complete transaction |
| User cancels CSV preview | Save nothing |

## 12. Process-to-Requirement Traceability

| Process | Related Requirements |
|---|---|
| BP-01 Manual Sales | FR-004 to FR-008 |
| BP-02 CSV Import | FR-009 to FR-012, FR-023 to FR-025 |
| BP-03 Stock Receipts | FR-014 |
| BP-04 Inventory Adjustments | FR-015 |
| BP-05 Inventory Monitoring | FR-016 to FR-017 |
| BP-06 Management Reporting | FR-018 to FR-022 |

## 13. Outstanding Design Questions

Before coding, the following matters require further specification:

1. How will refunds, voids, and sales returns work?
2. How will operational CSV imports be ordered when multiple transactions compete for stock?
3. How will duplicate transaction identifiers be scoped and generated?
4. What is the precise product and sales CSV template?
5. Which inventory adjustments require manager authorization?
6. Will authentication be included in the initial MVP?
7. What currencies, date formats, and price precision will be supported?

## 14. Next SDLC Activity

Review the business processes and identify any inconsistencies with the approved requirements.

Following process approval, develop the conceptual architecture, database relationships, and data-flow models.

No application code has been developed for this new BUS 510 project.

**Document Status:** Draft v0.1 — business process definitions for review.
