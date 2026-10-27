# Feasibility Assessment v0.1

**Project:** Retail Sales & Inventory Information System  
**Course:** BUS 510 — Management of Information Systems  
**Institution:** University of La Verne  
**Project Type:** Type 2 — Business Software Application Development  
**Business Case:** Community General Store (Hypothetical)  
**Date:** October 27, 2026  
**Status:** Draft — Feasibility and Scope Review

## 1. Purpose

This feasibility assessment evaluates whether the proposed Retail Sales & Inventory Information System can be developed and demonstrated within the BUS 510 course.

The assessment considers technical, economic, organizational, legal and ethical, and schedule feasibility.

It compares two development alternatives and recommends an achievable prototype scope.

## 2. Project Background

Community General Store is a hypothetical single-store retailer that sells household goods, toiletries, stationery, accessories, and everyday merchandise.

The business is assumed to maintain sales and inventory information using disconnected spreadsheets and manual processes.

The proposed system aims to improve record consistency, sales processing, inventory monitoring, and management reporting.

Professor Beheshtian-Ardakani confirmed that the project is suitable for BUS 510 Type 2 and that a prototype with necessary menus and some working functionality is sufficient.

## 3. Alternatives Considered

### Alternative A — Full Business Application

Develop a comprehensive system with complete transaction management, sophisticated CSV processing, advanced returns and voids, user authentication, extensive reporting, and production-oriented controls.

**Advantages:**
- Greater operational completeness.
- More advanced portfolio demonstration.
- Broader coverage of business scenarios.

**Disadvantages:**
- Larger development and testing workload.
- Increased risk of incomplete features.
- Greater implementation complexity.
- Less time available for academic documentation and evaluation.

### Alternative B — Functional Academic Prototype

Develop a smaller application with clear navigation, relational data storage, selected working sales and inventory functions, and management dashboards.

The prototype will demonstrate key business processes without requiring complete commercial functionality.

**Advantages:**
- Better alignment with the professor's guidance.
- Lower development risk.
- Easier to document and demonstrate.
- More time for testing, evaluation, and preparing the final report.

**Disadvantages:**
- Not suitable for unrestricted commercial deployment.
- Some business functions may be simplified.
- Advanced capabilities will remain future development opportunities.

**Preferred alternative: B — Functional Academic Prototype.**

## 4. Technical Feasibility

### Proposed Technology

| Technology | Intended Purpose |
|---|---|
| Python | Business logic and application development |
| Streamlit | Application interface and menus |
| SQLite | Relational data storage |
| pandas | CSV import and data processing |
| SQL | Database operations and reporting |
| pytest | Automated testing |
| GitHub | Version control and documentation |

These are project technology choices, not technologies mandated by BUS 510.

### Technical Capabilities Required

The prototype should demonstrate:

1. Product registration and retrieval.
2. Basic database persistence.
3. Sales entry and inventory validation.
4. Rejection of sales exceeding available stock.
5. Stock deductions for accepted sales.
6. Sales and inventory reporting.
7. Representative CSV import validation.

### Technical Risks

- Inconsistent inventory updates.
- Incorrect transaction calculations.
- Duplicate imported sales.
- Invalid CSV data.
- Database errors or application failures.
- Limited development time for advanced features.

### Mitigation

Use a modular software structure, defined business rules, small demonstration datasets, database constraints, transaction-level validation, and focused automated tests.

**Initial assessment:** Technically feasible for the proposed prototype, subject to implementation and testing.

## 5. Economic Feasibility

The project is expected to have relatively low direct software expenditure because the proposed development stack is available without mandatory commercial software licensing fees.

However, this does not mean development has zero economic cost.

### Resources

| Resource | Estimated Cost Treatment |
|---|---|
| Python, SQLite and proposed open-source packages | No required licensing expenditure assumed |
| VS Code | No required licensing expenditure assumed |
| GitHub private repository | Existing account and available service tier |
| Development laptop | Existing equipment |
| Internet and electricity | Existing resources; incremental cost not calculated |
| Development and testing time | Main resource commitment |
| Future commercial deployment | Excluded from the course prototype budget |

No monetary savings or return on investment are claimed at this stage.

### Economic Benefits

Potential benefits for a retailer include reduced manual reconciliation, quicker access to stock information, and more consistent reporting.

These benefits are expected, not yet measured.

### Economic Risks

The largest cost may be development effort, debugging, documentation, and ongoing support.

A full commercial implementation would require a separate financial estimate.

**Initial assessment:** Economically feasible as a student-developed prototype using existing resources. A quantified cost-benefit analysis remains pending.

## 6. Organizational Feasibility

The system is intended for a small general merchandise retailer with straightforward business operations.

### Proposed Users

- Store manager.
- Cashier.
- Stock clerk.
- Business owner.

### Potential Benefits

- Consistent transaction recording.
- Improved stock visibility.
- Reduced dependence on separate spreadsheets.
- Faster preparation of management reports.
- Clearer procedures for handling invalid records.

### Organizational Challenges

- Employee training.
- Resistance to changing familiar procedures.
- Dependence on accurate stock receipts and adjustments.
- Need for consistent recordkeeping.
- Responsibility for reviewing errors and alerts.

### Mitigation

Provide understandable screens, validation messages, clear operating procedures, and a user's manual.

Because Community General Store is hypothetical, user acceptance cannot be claimed as verified.

**Initial assessment:** Organizationally plausible, but actual adoption would require evaluation with real users.

## 7. Legal and Ethical Feasibility

The prototype will use fictional business records or appropriately licensed and attributed public datasets.

### Key Considerations

- Avoid storing real customer payment credentials.
- Avoid unnecessary personally identifying information.
- Clearly identify synthetic inventory records.
- Validate data before processing.
- Avoid misleading claims about system accuracy.
- Preserve traceable records of transactions and adjustments.
- Document the limitations of demonstration features.
- Follow the university's academic integrity requirements.

The application will not process actual electronic payments.

The proposed prototype does not establish compliance with every law applicable to a commercial retail system.

**Initial assessment:** Manageable for a fictional, local prototype using non-sensitive demonstration data, subject to responsible data handling.

## 8. Schedule Feasibility

The project will be developed within the BUS 510 academic period.

The eight SDLC stages described in the course lecture will guide milestone documentation.

The stages are not necessarily eight separate calendar weeks.

### Proposed Milestones

| SDLC Stage | Deliverable |
|---|---|
| 1. Project Initiation | Project Charter |
| 2. Systems Analysis and Feasibility | Business analysis, SRS and feasibility assessment |
| 3. Logical Analysis and Design | Process diagrams, architecture, database design, screen plans |
| 4. Development | Functional software prototype |
| 5. Implementation | Installation and demonstration procedures |
| 6. Operation | Test scenarios and demonstration evidence |
| 7. Post-audit Evaluation | Evaluation report and limitations |
| 8. Maintenance | Maintenance and future improvement plan |

The final report and presentation will follow the course materials.

### Schedule Risks

- Expanding features beyond the prototype scope.
- Spending excessive time on advanced returns processing.
- Delays from debugging or dependency issues.
- Insufficient time for user documentation and presentation preparation.

### Mitigation

Prioritize essential working features, establish milestones, review progress regularly, and defer nonessential enhancements.

**Initial assessment:** Feasible with the limited prototype scope. Exact milestone dates should be checked against the course schedule.

## 9. Proposed Prototype Priority Matrix

| Feature | Priority | Planned Treatment |
|---|---|---|
| Main navigation menus | Essential | Working |
| Product registration | Essential | Working |
| SQLite persistence | Essential | Working |
| Manual sales entry | Essential | Working |
| Insufficient-stock rejection | Essential | Working |
| Automatic deduction for accepted sales | Essential | Working |
| Inventory status | Essential | Working |
| Sales dashboard | Essential | Working |
| CSV file upload and preview | High | Working demonstration |
| Stock receipts | High | Working demonstration |
| Low-stock alerts | High | Working demonstration |
| Returns and voids | Extended | Basic demonstration if feasible |
| Full historical import reconciliation | Extended | Detailed design; full implementation may be deferred |
| Multi-user authentication | Extended | Future enhancement |
| Cloud deployment | Extended | Future enhancement |
| AI integration | Optional | Outside initial prototype |

Previously agreed requirements remain documented in the SRS. Features deferred from the academic prototype are not automatically removed from the longer-term project roadmap.

## 10. Preliminary Feasibility Findings

| Dimension | Assessment |
|---|---|
| Technical | Feasible for a limited prototype |
| Economic | Low expected direct expenditure |
| Organizational | Plausible for a small retailer |
| Legal and Ethical | Manageable with appropriate safeguards |
| Schedule | Feasible if scope is controlled |

These assessments are preliminary and will be revisited during system evaluation.

## 11. Recommendation

Proceed with Alternative B: a functional academic prototype of the Retail Sales & Inventory Information System.

Prioritize a coherent business workflow in which product records, sales, and inventory information interact through the database.

Develop the prototype independently of the earlier Retail AI Analytics Lab portfolio codebase.

Retain advanced functionality as a documented long-term software development roadmap.

## 12. Decision and Next Stage

**Feasibility Recommendation:** Proceed with functional academic prototype development, subject to requirements and design approval.

**Current Status:** Feasibility assessed at planning level; no application code implemented.

**Next SDLC Stage:** Logical Analysis and Design.

The next deliverables should include:

- Requirements-to-prototype scope matrix.
- Application architecture.
- Database entity and relationship design.
- Main application menu structure.
- Screen specifications.
- Data-flow and process diagrams.

The project should continue to meet the BUS 510 academic requirements while preserving opportunities for future professional software development.
