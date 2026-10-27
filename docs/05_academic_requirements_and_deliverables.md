# BUS 510 — Academic Requirements and Deliverables Register

**Project:** Retail Sales & Inventory Information System  
**Course:** BUS 510 — Management of Information Systems  
**Institution:** University of La Verne  
**Instructor:** Professor Mehdi Beheshtian-Ardakani  
**Project Type:** Type 2 — Business Software Application Development  
**Project Lead:** Frank Ddumba  
**Version:** 0.1  
**Status:** Academic requirements documented; implementation scope under review  
**Date:** October 27, 2026

## 1. Purpose

This document consolidates the BUS 510 academic instructions and establishes a deliverables register for the Retail Sales & Inventory Information System.

Its purpose is to ensure that development, documentation, demonstration, and evaluation align with the instructor's expectations.

Requirements explicitly stated in course materials are distinguished from project-specific implementation decisions and recommendations.

## 2. Official Project Type

The D2L Projects Types page defines Type 2 as developing software with the capabilities of a typical business application.

Professor Beheshtian-Ardakani confirmed by email dated October 26, 2026, that the proposed Retail Sales & Inventory Information System is a suitable Type 2 project.

He further clarified that full implementation is unnecessary: a prototype containing the necessary menus and some functionality is sufficient.

### Academic Implication

The project must demonstrate a business software application, but not necessarily a fully deployed commercial system.

## 3. Official Written Report Requirements

The Project Write-up instructions identify these assessment categories:

| Requirement | Points |
|---|---:|
| Title Page | 5 |
| Abstract | 5 |
| Table of Contents | 5 |
| Introduction | 5 |
| Detailed Study and Comparative Analysis | 40 |
| Recommendations | 5 |
| Conclusion | 5 |
| References, if applicable | 5 |
| Overall Quality | 10 |
| Justifying Points | 5 |
| Follows Editing Guidelines | 5 |
| Length | 5 |
| **Total Base Points** | **100** |
| Extra Credit | Up to 5 |

### Report Formatting

- Minimum 10 pages of main text, single-spaced, or 20 pages double-spaced.
- Times New Roman, 12-point font.
- One-inch margins.
- Avoid excessive gaps between sections.
- The title page, illustrations, long or numerous tables, references, and appendices do not count toward the minimum page requirement.
- Proofread spelling, grammar, organization, and clarity.
- Cite relevant sources and explain their connection to the analysis.

The instructions emphasize a non-technical focus in the main report, particularly in the detailed study.

Technical material may be placed in appendices where appropriate.

### Additional Instructor Requirement

Include a user's manual in the final report appendix.

## 4. Presentation Requirements

The D2L Presentation Suggestions document emphasizes:

- Introduction and conclusion.
- Identification and explanation of key issues.
- Discussion of strengths and weaknesses.
- Opportunity for questions and discussion.
- Clear, logical organization.
- Appropriate visual and audio presentation.
- Preparation and familiarity with the application.
- Professional communication and ability to answer questions.

The provided presentation guidance does not specify a mandatory number of slides or presentation duration.

## 5. Systems Development Life Cycle

The Week 8 lecture presents an eight-stage Systems Development Life Cycle.

The stages and proposed project deliverables are:

| Stage | Lecture Stage | Proposed Project Deliverable |
|---|---|---|
| 1 | Project Initiation | Project Charter and business justification |
| 2 | Systems Analysis and Feasibility Studies | Requirements, business process analysis, feasibility assessment |
| 3 | Logical Analysis and Design | Architecture, data model, business processes, interface designs |
| 4 | Actual Acquisition or Development | Working software prototype |
| 5 | Implementation | Installation and demonstration setup |
| 6 | Operation | Demonstration scenarios and test evidence |
| 7 | Post-audit Evaluation | Requirements evaluation, limitations, findings |
| 8 | Maintenance | Maintenance and improvement plan |

These deliverables are our proposed evidence for each SDLC stage. The lecture provides the stage framework but does not prescribe these exact document filenames.

### Development Method

The project will follow a structured SDLC with prototyping.

The prototype will be evaluated against selected requirements, with further refinements made when justified by the available course time.

## 6. Proposed Academic Prototype Scope

The proposed application will include the following navigation areas:

| Module | Planned Prototype Demonstration |
|---|---|
| Dashboard | Sales indicators and inventory alerts |
| Products | Add and view product records |
| Sales | Record a sale and reject insufficient stock |
| CSV Import | Upload, validate, and preview sales records |
| Inventory | View stock and record receipts |
| Reports | Display sales and inventory summaries |
| Returns and Voids | Basic workflow where feasible; otherwise documented as deferred |

### Proposed Technology

- Python
- Streamlit
- SQLite
- SQL
- pandas
- pytest
- Git and GitHub

These technologies are our design choices, not a mandated stack specified in the provided BUS 510 instructions.

## 7. Prototype Priority Levels

### Priority 1 — Core Working Features

- Application navigation and screens.
- Product registration and retrieval.
- SQLite persistence.
- Manual sale recording.
- Inventory availability checking.
- Insufficient-stock rejection.
- Stock deduction for accepted sales.
- Basic dashboard and inventory reports.

### Priority 2 — Additional Demonstration Features

- CSV import preview and validation.
- Partial-batch transaction processing.
- Stock receipt recording.
- Low-stock alerts.
- Report filters and export.

### Priority 3 — Extended Features

- Detailed returns and void processing.
- Advanced import recovery.
- User authentication and permissions.
- Cloud deployment.
- Expanded automated testing.
- AI functionality.

These priorities are proposed implementation choices and remain subject to final scope review.

## 8. Existing Project Artifacts

The new, independent BUS 510 GitHub repository contains or is planned to contain:

| Artifact | Current Status |
|---|---|
| Project Charter v0.2 | Documented |
| Business Problem Analysis v0.1 | Documented |
| SRS v0.1 with later amendments | Draft documented |
| Business Process Modeling v0.1 | Draft prepared; GitHub status to be verified |
| Academic Requirements Register v0.1 | This document |
| Feasibility Assessment | Next milestone |
| Architecture and Database Design | Pending |
| Software Prototype | Not started |
| Test Results | Pending |
| User's Manual | Pending |
| Final Report | Pending |
| Final Presentation | Pending |

Existing planning documents may be revised to distinguish the BUS 510 prototype from the full long-term application.

## 9. Final Report Evidence Plan

### Introduction
Business context, objectives, motivation, and organization of the report.

### Detailed Study and Comparative Analysis
Compare the proposed application with the hypothetical spreadsheet-based business process, including advantages, disadvantages, business benefits, feasibility, SDLC stages, prototype design, demonstration findings, and limitations.

### Recommendations
Propose improvements based on observed prototype results.

### Conclusion
Present an evaluation of the project's significance, limitations, and potential application to business information management.

### References
Document sources used in the report.

### Appendices
Include the user's manual, technical diagrams, representative screenshots, and supporting evidence as appropriate.

## 10. Development Evidence

GitHub will preserve the project's development history, including:

- Requirements and decisions.
- Documentation revisions.
- Prototype source code.
- Database design.
- Test specifications and outcomes.
- Maintenance and improvement notes.

The original Retail AI Analytics Lab remains a separate portfolio project. The BUS 510 application will be implemented independently.

## 11. Scope Control

Before introducing a significant new feature, assess:

1. Whether it supports Type 2 project objectives.
2. Whether it contributes to a required SDLC deliverable.
3. Whether it is needed for the functional prototype.
4. Whether it is feasible within the course schedule.
5. Whether it is better treated as a post-course enhancement.

Full commercial functionality is not required for BUS 510.

## 12. Remaining Academic Matters

- Confirm the actual project submission date from the course schedule or assignments.
- Confirm presentation duration or slide limits if separately specified.
- Confirm any team or peer-evaluation requirements applicable to this project.
- Verify that the final report matches the official write-up guidance.
- Maintain stage-specific milestones and evidence.

## 13. Next Milestone

Complete a feasibility assessment covering:

- Technical feasibility.
- Economic feasibility.
- Organizational feasibility.
- Legal and ethical constraints.
- Schedule feasibility.
- Prototype scope and expected limitations.

Following feasibility assessment and scope review, proceed with system architecture and database design.

**Status:** Academic requirements register v0.1 — for project planning and subsequent revision.
