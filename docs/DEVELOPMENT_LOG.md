# Dastak — Development log

One entry per task; short reasons only. Read with [roadmap](ROADMAP.md) and [decision log](DECISION_LOG.md). Record actual changed paths, not guessed names.

## Task index

| ID | Task | Status | Feature files changed | Date |
|---|---|---|---:|---|
| DAS-001 | Initial repository and Python environment | Completed | Historical count not recorded | 2026-12-26 |
| DAS-002 | Connect PostgreSQL to Dastak | User-reported (not verified) | Unknown | 2026-12-26 |
| DAS-003 | Configure Codex mentoring and tracking | Completed | 1 (+ log) | 2026-12-26 |
| DAS-004 | Inspect Olist dataset and repository | Completed | 1 | 2026-12-26 |
| DAS-005 | Define orders and items schema | Completed | 1 | 2026-12-26 |
| DAS-006 | Validate schema in an isolated PostgreSQL transaction | Completed | 1 | 2026-12-26 |
| DAS-007 | Build order-level rollup view | Completed | 1 | 2026-12-26 |
| DAS-008 | Define delivery labels | Completed | 1 | 2026-12-26 |
| DAS-009 | Add SQL quality checks | Completed | 1 | 2026-12-26 |
| DAS-010 | Build transactional CSV loader | Completed | 2 | 2026-12-26 |
| DAS-011 | Load and validate local Olist orders and items | Completed | 1 | 2026-12-26 |

## DAS-001 — Initial repository and Python environment

- **Why:** Establish reproducible development foundation.
- **Related files:** `requirements.txt`, `requirements-lock.txt`, `.gitignore`, `README.md`, `docs/ROADMAP.md`.
- **Changed files:** Historical exact list/count not reconstructed.
- **Verification:** Repository published; user reported dependency setup and successful pip check.
- **Commit:** See initial repository history.

## DAS-002 — Connect PostgreSQL to Dastak

- **Why:** Enable SQL data ingestion and feature engineering.
- **Related files:** `.env.example`; local `.env` (ignored; do not disclose contents).
- **Changed files:** Not independently inspected; no application code changes confirmed.
- **Verification:** User reported successful app/database connection.
- **Status:** User-reported; verify locally when needed.

## DAS-003 — Configure Codex mentoring and tracking

- **Why:** Explain every task and maintain traceable file-level history.
- **Feature files changed:** 1.
- **File changes:**

| File | Action | Reason |
|---|---|---|
| `AGENTS.md` | Modified | Require concise plans, approval and file-level summaries. |
| `docs/DEVELOPMENT_LOG.md` | Added (tracking) | Preserve task history and changed-file reasons. |

- **Verification:** Repository documentation updated; no runtime tests applicable.
- **Commit:** `faf10c4056200a0300605522847cb5a019e82d8b` (agent instructions); log creation is a separate commit.

## DAS-004 — Inspect Olist dataset and repository

- **Status:** Completed.
- **Date:** 2026-12-26
- **Why now:** Understand source data before designing tables.
- **Why needed:** Validate join keys and identify approval-time and label constraints.
- **Result:** Documented local schemas, counts, key checks, timestamp coverage and leakage risks.
- **Feature files changed:** 1.

| File | Action | Reason |
|---|---|---|
| `docs/DATA_AUDIT.md` | Added | Record audit findings and reproducible checks. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Read all nine local CSVs with pandas; checked keys, references, timestamp parsing and eligible cohort counts. No database writes or model training. Source version and terms remain unverified.
- **Commit:** Pending commit.
- **Suggested commit:** `docs: record Olist dataset audit`
- **Next task:** Design the PostgreSQL orders/items schema and fixture rollup to validate order-level joins.

## DAS-005 — Define orders and items schema

- **Status:** Completed (script authored; database execution unverified).
- **Date:** 2026-12-26
- **Why now:** The local audit confirmed order and item keys.
- **Why needed:** Enforce order identity, item uniqueness and valid order references.
- **Result:** Added an initial PostgreSQL schema script using source column names.
- **Feature files changed:** 1.

| File | Action | Reason |
|---|---|---|
| `sql/01_schema.sql` | Added | Define orders, items, keys and basic value constraints. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Static checks confirmed source column coverage and key declarations. `python -m pytest` collected zero tests (exit 5). `python -m ruff check .` passed with no Python files to check. SQL was not executed against PostgreSQL.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: define PostgreSQL orders and items schema`
- **Next task:** Validate the schema in an isolated test database or temporary schema and build a synthetic fixture load.

## DAS-006 — Validate schema in an isolated PostgreSQL transaction

- **Status:** Completed.
- **Date:** 2026-12-26.
- **Why now:** Verify the authored schema before loading real data.
- **Why needed:** Confirm PostgreSQL enforces keys, references and value constraints.
- **Result:** Synthetic inserts and constraint assertions passed on PostgreSQL 18.7. The unique test schema and rows were rolled back.
- **Feature files changed:** 1.

| File | Action | Reason |
|---|---|---|
| `tests/integration/01_schema_test.sql` | Added | Test valid inserts and rejection of duplicate keys, orphan items and invalid values. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Ran the schema and test SQL through psycopg with a unique schema name and rollback. PostgreSQL returned server version 180007; all assertions passed. The initial sandbox connection timed out; the local connection succeeded with approved elevated access. No persistent schema or rows were committed. Pytest collected zero tests (exit 5); Ruff found no Python files to check (exit 0).
- **Commit:** Pending commit.
- **Suggested commit:** `test: validate order schema constraints in PostgreSQL`
- **Next task:** Build the order rollup query and compare its output with the synthetic expected results.

## DAS-007 — Build order-level rollup view

- **Status:** Completed.
- **Date:** 2026-12-26
- **Why now:** Orders and items passed schema constraint tests.
- **Why needed:** Produce one row per order for downstream feature construction.
- **Result:** Added a view that aggregates items before a left join. Orders without items retain a zero count and zero totals by convention. Labels remain separate.
- **Feature files changed:** 1.

| File | Action | Reason |
|---|---|---|
| `sql/03_order_rollup.sql` | Added | Define order-level item counts and monetary totals. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Ran schema and view in a unique PostgreSQL 18.7 test schema. Compared all three fixture rows with expected counts and totals; an additional order without items was retained. Transaction rolled back. Label values were not tested in this task.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: add order-level item rollup view`
- **Next task:** Define the separate label query to validate date-based lateness and unknown outcomes.

## DAS-008 — Define delivery labels

- **Status:** Completed.
- **Date:** 2026-12-26.
- **Why now:** The order rollup is verified.
- **Why needed:** Provide a consistent target for late delivery while preserving unknown outcomes.
- **Result:** Added a separate label view comparing stored calendar dates for delivered orders with both timestamps. Approval eligibility remains a downstream filter.
- **Feature files changed:** 1.

| File | Action | Reason |
|---|---|---|
| `sql/04_label.sql` | Added | Define date-based lateness and unknown labels. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** PostgreSQL 18.7 matched fixture labels 0, 1 and NULL. Additional checks covered a missing promise, a canceled order and same-date delivery. The test transaction was rolled back.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: define date-based delivery labels`
- **Next task:** Add data-quality checks for order grain, totals and label coverage before real-data loading.

## DAS-009 — Add SQL quality checks

- **Status:** Completed.
- **Date:** 2026-12-26.
- **Why now:** The schema, rollup and label views are available.
- **Why needed:** Detect inconsistent order grain, item totals and labels before training.
- **Result:** Added assertions and a descriptive coverage query. Unknown labels and missing items are counted without automatically failing the check.
- **Feature files changed:** 1.

| File | Action | Reason |
|---|---|---|
| `sql/05_quality_checks.sql` | Added | Assert rollup and label consistency and report coverage. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** PostgreSQL 18.7 passed the synthetic fixture. Deliberately incorrect totals, labels and rollup grain each raised the expected error. All test changes were rolled back. Full Olist SQL validation remains pending.
- **Commit:** Pending commit.
- **Suggested commit:** `test: add SQL quality checks for order data`
- **Next task:** Implement a reproducible local data loader with explicit CSV mappings and validate it on synthetic fixtures before loading Olist.

## DAS-010 — Build transactional CSV loader

- **Status:** Completed.
- **Date:** 2026-12-26
- **Why now:** SQL transformations passed synthetic checks.
- **Why needed:** Load orders and items consistently without partial imports.
- **Result:** Added a streaming CSV validator and opt-in PostgreSQL COPY loader. Both tables load in one transaction. Existing keys are never replaced.
- **Feature files changed:** 2.

| File | Action | Reason |
|---|---|---|
| `src/dastak/data/load_orders.py` | Added | Map and validate source columns, then optionally load them atomically. |
| `tests/unit/test_load_orders.py` | Added | Test parsing, column mapping and safe validation errors. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Pytest passed 11 tests; Ruff passed. The local CSV dry run validated 99,441 orders and 112,650 items. A rolled-back PostgreSQL 18.7 test verified COPY, rollback on an orphan item and duplicate rejection. No real data was loaded into PostgreSQL.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: add transactional Olist order CSV loader`
- **Next task:** Run the full Olist load in the intended development schema and verify quality checks after explicit approval.

## DAS-011 — Load and validate local Olist orders and items

- **Status:** Completed.
- **Date:** 2026-12-26
- **Why now:** The loader and SQL checks passed synthetic tests.
- **Why needed:** Establish the local dataset for EDA and model preparation.
- **Result:** Created the previously absent `dastak` schema, loaded orders and items, and created the rollup and label views. Committed after all quality checks passed.
- **Feature files changed:** 1.

| File | Action | Reason |
|---|---|---|
| `sql/01_schema.sql` | Modified | Clarify that existing tables are not replaced and remove the stale execution note. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** PostgreSQL 18.7 contained 99,441 orders, 112,650 items, 99,441 rollup rows and 99,441 label rows. SQL quality assertions passed. Coverage included 160 missing approvals, 775 orders without items, 89,936 on-time labels, 6,534 late labels and 2,971 unknown labels. Of approved orders, 96,456 had labels, including 6,534 late. Counts matched the local audit. No existing objects were replaced.
- **Commit:** Pending commit.
- **Suggested commit:** `docs: clarify schema initialization after Olist import`
- **Next task:** Audit approval-time cohorts and define chronological split boundaries before EDA and baseline training.

---

## Entry template — append for each new task

### DAS-NNN — Task title

- **Status:** Planned / In progress / Completed / Blocked / User-reported
- **Date:** YYYY-MM-DD
- **Why now:** One short line.
- **Why needed:** One short line.
- **Result:** One short line.
- **Feature files changed:** N (exclude this log itself; include docs/tests related to feature).

| File (exact repository path) | Action | Reason (short) |
|---|---|---|
| `path/to/file` | Added / Modified / Renamed / Deleted | One-line reason. |

- **Related unchanged files:** Paths, if useful.
- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Test command/result or not applicable/not verified.
- **Commit:** Actual SHA or pending.
- **Next task:** Short title — one-line reason.

Update the index after every task. For tasks without file changes, record 0 and explain why. Preserve historical entries; never invent paths, test results or counts. 
