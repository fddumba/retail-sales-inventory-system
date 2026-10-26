# Project Charter — Retail Sales & Inventory Information System

**Course:** BUS 510 — Management of Information Systems  
**Project Type:** Type 2 — Business Software Application Development  
**Institution:** University of La Verne  
**Project Lead:** Frank Ddumba  
**Version:** 0.2  
**Status:** Draft — pending instructor guidance  
**Date:** October 26, 2026

## 1. Project Background

Community General Store is a hypothetical single-store general merchandise retailer that sells household goods, toiletries, stationery, accessories, and everyday products.

The business currently relies on separate spreadsheets and manual processes for recording sales and maintaining inventory information. This creates risks of inconsistent records, delayed stock updates, and inefficient management reporting.

This project proposes a new, independently developed business information system. It will remain separate from the existing Retail AI Analytics Lab portfolio project.

## 2. Business Problem

Disconnected sales and inventory records can cause:
- Inaccurate or inconsistent management information.
- Delays in updating available stock.
- Data entry errors and duplicate transactions.
- Limited visibility into sales and product performance.
- Difficulty identifying products requiring replenishment.

## 3. Project Objective

Develop and demonstrate a functional, database-backed retail sales and inventory information system that supports manual transaction recording, CSV data import, validation, persistent storage, inventory updates, and management reporting.

## 4. Stakeholders and Users

- Store owner or manager — monitors business performance and inventory.
- Cashier — records retail sales.
- Stock clerk — maintains product and stock records.
- Student developer — designs, builds, documents, and tests the system.
- BUS 510 instructor — evaluates the academic project.

## 5. Proposed MVP Scope

The application will support:
1. Product record management.
2. Manual recording of sales transactions.
3. Importing structured sales data from CSV files.
4. Validation and duplicate prevention.
5. Storage of records in a SQLite relational database.
6. Inventory quantities and stock movement recording.
7. Stock deductions for accepted operational sales.
8. Low-stock alerts using defined thresholds.
9. Sales KPIs and management dashboards.
10. Basic reports and data export.

Historical data imports must be distinguished from operational sales to prevent unintended stock deductions.

## 6. Initial Scope Exclusions

- Online payment processing.
- A complete point-of-sale hardware integration.
- Multiple store locations.
- Advanced supplier purchasing automation.
- Complex user permissions.
- Machine learning or autonomous AI agents.
- Enterprise-scale cloud deployment.

## 7. Proposed Technology

- Python — application and business logic.
- Streamlit — user interface and reporting.
- SQLite — relational data storage.
- SQL — data queries and reporting.
- pandas — CSV processing.
- pytest — automated testing.
- Git and GitHub — version control and project documentation.

## 8. Business Rules — Initial Decisions

**DD-001:** The system will support both manual sales entry and CSV import.

**DD-002:** Accepted new operational sales will reduce inventory, with transaction and stock changes saved atomically.

**DD-003 (proposed):** A sale exceeding available stock will be rejected unless an approved exception policy is introduced.

**DD-004 (proposed):** Historical sales imports will not automatically deduct current inventory.

**DD-005 (proposed):** Duplicate imports and invalid records must not produce repeated inventory movements.

All proposed rules will be refined during requirements engineering.

## 9. Information System Components

- **People:** Store manager, cashier, stock clerk, developer.
- **Procedures:** Sales recording, CSV import, validation, stock maintenance, reporting.
- **Data:** Products, sales transactions, inventory balances, stock movements.
- **Software:** Python application, Streamlit, SQLite, supporting modules.
- **Hardware:** Store and development computers.
- **Networks:** Local operation initially; network deployment considered later.

## 10. Expected Benefits

- More consistent retail records.
- Faster access to sales and inventory information.
- Improved detection of low-stock products.
- Reduced manual report consolidation.
- Greater traceability of transaction and stock changes.

These are expected benefits, not yet measured outcomes.

## 11. Success Criteria

The system should demonstrate:
- Successful manual sales entry and CSV import.
- Appropriate validation and error reporting.
- Persistent SQLite data storage.
- Accurate sales and inventory calculations.
- Duplicate transaction protection.
- Working low-stock alerts.
- Functional management reports.
- Passing tests for critical business logic.
- A reproducible project demonstration.

## 12. Key Risks

- Eight-week academic time constraints.
- Absence of complete inventory information in the original UCI retail dataset.
- Complexity of reconciling historical imports with current inventory.
- Scope expansion beyond course requirements.
- Instructor deliverables and grading criteria not yet confirmed.

## 13. Expected Deliverables

- Project Charter.
- Business Problem Analysis.
- Requirements Specification.
- Business process and architecture diagrams.
- Relational database design.
- Functional application.
- Automated test evidence.
- Demonstration and evaluation materials.
- Final academic report and presentation, subject to instructor guidance.

## 14. Development Approach

Business Problem → Requirements Engineering → System Architecture → Implementation → Testing → Demonstration → Evaluation.

Application coding will begin only after the initial scope and requirements have been reviewed and agreed.

## 15. Approval Status

**Draft v0.2 — Pending scope and requirements review and Professor Beheshtian-Ardakani's guidance.**

This charter is a planning baseline and may be revised to align with the instructor's official Type 2 project requirements.
