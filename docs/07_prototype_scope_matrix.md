# Requirements-to-Prototype Scope Matrix v0.1

**Project:** Retail Sales & Inventory Information System  
**Course:** BUS 510 — Management of Information Systems  
**Project Type:** Type 2 — Business Software Application Development  
**Business Case:** Community General Store (Hypothetical)  
**Project Lead:** Frank Ddumba  
**Date:** October 27, 2026  
**Status:** Proposed Prototype Scope — Pending Baseline Review

## 1. Purpose

This document establishes the proposed functional boundaries of the BUS 510 Retail Sales & Inventory Information System prototype.

It maps requirements from the Software Requirements Specification (SRS) to planned application functionality and verification evidence.

The scope reflects Professor Beheshtian-Ardakani's guidance that a functional business application prototype, containing the necessary menus and some working capabilities, is sufficient for BUS 510.

The complete SRS remains the longer-term requirements reference.

## 2. Scope Classification

**P1 — Core Working Functionality**

A feature that must operate with stored demonstration data and produce testable results.

**P2 — Simplified Prototype Functionality**

A feature that must demonstrate selected functionality but is not required to provide every capability described in the full SRS.

**P3 — Future Enhancement**

A feature retained in the requirements documentation but excluded from the committed BUS 510 implementation baseline.

A visible menu or mockup alone does not constitute a completed working feature.

## 3. Functional Requirements Mapping

### 3.1 Product Management

| Requirement | Description | Priority | Expected Evidence |
|---|---|---|---|
| FR-001 | Create product records | P1 | Valid product saved and retrieved |
| FR-002 | Update product information | P2 | Selected product fields updated |
| FR-003 | Prevent duplicate product identifiers | P1 | Duplicate registration rejected |

### 3.2 Manual Sales

| Requirement | Description | Priority | Expected Evidence |
|---|---|---|---|
| FR-004 | Record sales with line items | P1 | Completed sale displayed |
| FR-005 | Validate sales entries | P1 | Invalid sale rejected |
| FR-006 | Reject insufficient-stock sales | P1 | Stock shortage prevents sale |
| FR-007 | Deduct inventory for accepted sales | P1 | Balance changes correctly |
| FR-008 | Preserve atomic transaction consistency | P1 | Failure leaves no partial sale or stock update |

Approved BR-010 also applies: a multi-product sale must succeed or fail as one complete transaction.

### 3.3 CSV Import

| Requirement | Description | Priority | Expected Evidence |
|---|---|---|---|
| FR-009 | Upload and preview CSV data | P2 | Validation preview displayed |
| FR-010 | Validate complete imported transactions | P2 | Invalid records identified |
| FR-011 | Partial batch acceptance with atomic commits | P3 | Deferred; documented design |
| FR-012 | Prevent duplicate imported transactions | P3 | Deferred; documented design |
| FR-023 | Separate historical and operational imports | P3 | Deferred; documented design |
| FR-024 | Report accepted, rejected and skipped transactions | P2 | Preview counts and reasons, clearly identified as uncommitted |
| FR-025 | Require confirmation before committing an import | P3 | Deferred until import persistence is implemented |

For the BUS 510 prototype, CSV upload and validation will be demonstrated without promising complete operational import processing.

The previously approved DD-003 policy remains valid for the longer-term implementation.

### 3.4 Inventory Management

| Requirement | Description | Priority | Expected Evidence |
|---|---|---|---|
| FR-013 | Establish opening inventory | P1 | Opening stock saved |
| FR-014 | Record stock receipts | P1 | Stock receipt increases balance |
| FR-015 | Record inventory adjustments | P3 | Deferred workflow and rules |
| FR-016 | Display current stock | P1 | Stored balances displayed |
| FR-017 | Generate low-stock alerts | P1 | Products at or below threshold identified |

### 3.5 Management Reporting

| Requirement | Description | Priority | Expected Evidence |
|---|---|---|---|
| FR-018 | Sales dashboard | P1 | Revenue and transaction indicators |
| FR-019 | Product performance reports | P2 | Product sales summary |
| FR-020 | Inventory status reports | P1 | Stock and low-stock information |
| FR-021 | Report filtering | P2 | Date or product filter |
| FR-022 | Export reports | P3 | Deferred to future development |

### 3.6 Sales Returns and Voids

The scope of returns and completed-sale voiding was approved in principle under DD-004. Detailed processing requirements include FR-026 through FR-033.

| Requirement | Description | Priority |
|---|---|---|
| FR-026 | Record linked returns | P3 |
| FR-027 | Prevent excessive or duplicate returns | P3 |
| FR-028 | Record refunds | P3 |
| FR-029 | Handle resalable and damaged returns | P3 |
| FR-030 | Preserve original transactions and reversal history | P3 |
| FR-031 | Void completed sales | P3 |
| FR-032 | Apply atomic return and void processing | P3 |
| FR-033 | Distinguish pending cancellation from completed-sale voiding | P2 for cancelling uncommitted entries; P3 for completed-sale voiding |

The Sales menu may display an explanation of planned returns and voids, but it must not imply those processes are functional until implemented and tested.

## 4. Proposed Application Menus

### Dashboard
Sales totals, transaction counts and low-stock indicators.

### Products
Create products, view existing products and demonstrate selected updates.

### Sales
Record sales, validate available stock and display accepted or rejected transactions.

### CSV Import
Upload a sample CSV file, preview records and display validation findings.

### Inventory
Establish opening inventory, record stock receipts, display balances and identify low-stock products.

### Reports
Display selected sales and inventory summaries with limited filtering.

The menu structure is a project design decision rather than an explicit menu list supplied by the instructor.

## 5. Central End-to-End Business Scenario

The prototype must demonstrate the following:

1. Create a product with a unique identifier, selling price and reorder threshold.
2. Establish its opening inventory at 30 units.
3. Record an operational sale of 5 units.
4. Confirm the sale is saved and the stock balance becomes 25 units.
5. Attempt a second sale exceeding the remaining stock.
6. Confirm that the excessive sale is rejected and stock remains unchanged.
7. Receive 10 additional units.
8. Confirm the new stock balance becomes 35 units.
9. Review the relevant sales totals and inventory information in the dashboard.

The demonstration must use consistent database records rather than unrelated, hard-coded screen values.

## 6. Cross-Cutting Quality Requirements

The prototype shall prioritize:

- SQLite database persistence.
- Unique product identifiers and appropriate database constraints.
- Validation of sales quantities and stock availability.
- Atomic commits for operational sales.
- Clear user-facing error messages.
- Separation of interface logic from database and business rules.
- Repeatable tests of core calculations.
- A documented setup and demonstration procedure.
- No real payment processing or unnecessary personal information.

Full multi-user authentication and commercial deployment controls remain outside the prototype baseline.

## 7. Acceptance Evidence

| Evidence ID | Demonstration |
|---|---|
| DEMO-001 | Product saved and retrieved |
| DEMO-002 | Duplicate product rejected |
| DEMO-003 | Opening inventory established |
| DEMO-004 | Multi-product sale saved as a complete transaction |
| DEMO-005 | Insufficient-stock transaction rejected in full |
| DEMO-006 | Accepted sale updates inventory |
| DEMO-007 | Stock receipt increases inventory |
| DEMO-008 | Low-stock alert correctly triggered |
| DEMO-009 | Dashboard reflects persisted sales |
| DEMO-010 | CSV import preview identifies invalid input |
| DEMO-011 | Reports summarize selected stored data |

Results must be recorded after implementation; this document defines planned evidence, not tests that have already passed.

## 8. Academic Deliverables

The project will support:

- SDLC stage deliverables.
- Business problem and comparative analysis.
- Requirements documentation.
- Feasibility assessment.
- System architecture and database design.
- Working software prototype.
- Screenshots and functional test evidence.
- User's manual in the report appendix.
- Final written report following the BUS 510 Project Write-up format.
- Presentation following the course guidance.

## 9. Relationship to the Full SRS

This matrix narrows the BUS 510 implementation commitment but does not erase previously agreed business requirements.

P3 features remain part of the future development roadmap unless explicitly removed through a later requirements decision.

Any implementation of a P3 feature must still follow its approved data integrity and business rules.

Changes to the priority matrix should be documented before development work is expanded.

## 10. Risks and Limitations

- Limited time for development and documentation.
- Potential complexity in multi-line sales.
- Differences between historical data and live operational stock.
- CSV validation without complete database import processing.
- Returns and voids deferred from the working prototype.
- Use of hypothetical business users and sample data.
- Limited real-world user acceptance evidence.

## 11. Scope Recommendation

Proceed with the P1 core working features and selected P2 demonstrations.

Treat P3 requirements as future enhancements for the full software portfolio application.

The purpose is to deliver a coherent, testable information system prototype, rather than a broad collection of partially implemented features.

## 12. Approval and Next Stage

**Status:** Proposed for review.

Following scope approval, proceed to SDLC Stage 3:

1. Conceptual architecture.
2. Relational data modeling.
3. Application navigation and screen design.
4. Data-flow modeling.
5. Core business-rule and acceptance-test planning.

No application code has been implemented at this stage.
