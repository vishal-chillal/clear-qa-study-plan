# CLEAR Perpetual QA Study Plan & Portfolio

A structured, hands-on QA engineering learning repository covering Agile test management, UI automation, CI/CD, database/ETL validation, integration testing, and banking domain concepts.

---

## Study Plan & Progress Tracker

| Week | Learning Phase | Learning Area | Status | Deliverable / Folder |
| :---: | :--- | :--- | :---: | :--- |
| 1 | Foundation | **Jira + Xray** | Completed | [`01-jira-xray/`](./01-jira-xray) *(Sample test cycle, traceability & defect)* |
| 1 | Foundation | **Git + GitHub** | Completed | [RBAC Sample Repo](https://github.com/vishal-chillal/role-based-access-control-system) |
| 2 | Foundation | **Playwright (Python)** | Not Started | [`02-playwright-basics/`](./02-playwright-basics) |
| 3 | Applied Learning | **Playwright – Advanced** | Not Started | [`03-playwright-advanced/`](./03-playwright-advanced) |
| 4 | Applied Learning | **CI/CD (GitHub Actions)** | Not Started | [`.github/workflows/`](./.github/workflows) |
| 5 | Applied Learning | **Database Testing (SQL)** | Not Started | [`05-database-testing/`](./05-database-testing) |
| 6 | Applied Learning | **ETL Concepts** | Not Started | [`06-etl-concepts/`](./06-etl-concepts) |
| 7 | Integration | **Integration Testing (Manual + Auto)** | Not Started | [`07-integration-testing/`](./07-integration-testing) |
| 8 | Integration | **SIT – System Integration Testing** | Not Started | [`08-sit-mini-pack/`](./08-sit-mini-pack) |
| 8 | Domain Foundation | **Banking Training & Concepts** | Not Started | [`09-banking-domain/`](./09-banking-domain) |

---

## Repository Structure

```text
.
├── .github/
│   └── workflows/               # Week 4: GitHub Actions CI pipelines for Playwright/Pytest
├── 01-jira-xray/                # Week 1: Jira/Xray workflow notes, traceability & evidence screenshots
├── 02-playwright-basics/        # Week 2: Python + Playwright POM suite (positive & negative tests)
├── 03-playwright-advanced/      # Week 3: Frames, pop-ups, network interception, traces & debug notes
├── 05-database-testing/         # Week 5: SQL validation pack (joins, duplicates, integrity checks)
├── 06-etl-concepts/             # Week 6: ETL test scenarios & source-to-target reconciliation checklist
├── 07-integration-testing/      # Week 7: E2E API + UI + SQL integration test pack
├── 08-sit-mini-pack/            # Week 8: Banking SIT flow diagram, RTM, test cases & defect log
├── 09-banking-domain/           # Week 8: Banking glossary & transaction lifecycle notes
├── .gitignore
├── requirements.txt
└── README.md