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
| DAS-012 | Audit chronological cohorts and define split policy | Completed | 1 | 2026-12-26 |
| DAS-013 | Implement SQL cohort extraction | Completed | 2 | 2026-12-26 |
| DAS-014 | Generate training EDA report and figures | Completed | 8 | 2026-12-26 |
| DAS-015 | Implement training-fitted preprocessing | Completed | 3 | 2026-12-26 |
| DAS-016 | Add approval-time calendar features | Completed | 5 | 2026-12-26 |
| DAS-017 | Connect and run baseline training | Completed | 6 | 2026-12-27 |
| DAS-018 | Benchmark classifiers on validation | Completed | 4 | 2026-12-27 |
| DAS-019 | Audit promised lead and rerun benchmark | Completed | 11 | 2026-12-27 |
| DAS-020 | Audit composition and geography availability | Completed | 3 | 2026-12-27 |
| DAS-021 | Diagnose label-maturity bias | Completed | 8 | 2026-12-27 |
| DAS-022 | Audit fixed-follow-up windows | Completed | 8 | 2026-12-27 |
| DAS-023 | Run 30-day sensitivity benchmark | Completed | 5 | 2026-12-27 |
| DAS-024 | Define full-queue evaluation and audit coverage | Completed | 8 | 2026-12-27 |
| DAS-025 | Benchmark the full validation queue | Completed | 10 | 2026-12-27 |
| DAS-026 | Analyze validation calibration and errors | Completed | 11 | 2026-12-27 |
| DAS-027 | Freeze logistic model and evaluation policy | Completed | 6 | 2026-12-27 |
| DAS-028 | Evaluate the frozen model on the holdout | Completed | 10 | 2026-12-27 |
| DAS-029 | Write the ML pipeline learning guide | Completed | 1 | 2026-12-27 |
| DAS-030 | Build the FastAPI prediction service | Completed | 7 | 2026-12-28 |
| DAS-031 | Build and launch the Streamlit explorer | Completed | 5 | 2026-12-28 |
| DAS-032 | Simplify the dashboard prediction view | Completed | 3 | 2026-12-28 |
| DAS-033 | Copy review dashboard and add light theme | Completed | 4 | 2026-12-28 |
| DAS-034 | Add CSV scoring, queue controls and theme toggle | Completed | 7 | 2026-12-28 |
| DAS-035 | Expand the review workspace | Completed | 6 | 2026-12-28 |
| DAS-036 | Copy the polished dashboard and glass theme | Completed | 2 | 2026-12-28 |
| DAS-037 | Streamline dashboard and paginate review queue | Completed | 6 | 2026-12-28 |
| DAS-038 | Inspect all raw Olist tables | Completed | 0 | 2026-12-28 |
| DAS-039 | Prepare experimental logistics training data | Completed | 10 | 2026-12-28 |
| DAS-040 | Build leakage-aware training pipelines | Completed | 5 | 2026-12-28 |
| DAS-041 | Train and compare logistics models | Completed | 4 | 2026-12-28 |
| DAS-042 | Diagnose logistics features and calibration | Completed | 4 | 2026-12-28 |
| DAS-043 | Build experimental logistics dashboard | Completed | 4 | 2026-12-28 |
| DAS-044 | Freeze independently evaluated candidate | Blocked | 0 | 2026-12-28 |
| DAS-045 | Launch logistics dashboard | Completed | 0 | 2026-12-28 |
| DAS-046 | Unify logistics order workspace | Completed | 5 | 2026-12-28 |
| DAS-047 | Consolidate unified workspace and remove legacy files | Completed | 29 | 2026-12-28 |
| DAS-048 | Consolidate documentation | Completed | 19 | 2026-12-28 |
| DAS-049 | Integrate supplied logo | Completed | 5 | 2026-12-28 |
| DAS-050 | Audit availability and prepare independent evaluation | Blocked | 7 | 2026-12-28 |
| DAS-051 | Remove previous model charts | Completed | 9 | 2026-12-28 |
| DAS-052 | Consolidate dashboard entrypoint | Completed | 5 | 2026-12-28 |
| DAS-053 | Selective dashboard redesign | Completed | 4 | 2026-12-28 |
| DAS-054 | Implement responsive workspace design | Completed | 5 | 2026-12-28 |
| DAS-055 | Fit desktop workspace and move feedback to popups | Completed | 4 | 2026-12-28 |
| DAS-056 | Refine sidebar, queue and item entry | Completed | 5 | 2026-12-28 |
| DAS-057 | Restore sidebar and animate logo control | Completed | 1 | 2026-12-28 |
| DAS-058 | Compact metrics comparison | Completed | 1 | 2026-12-28 |
| DAS-059 | Restore dark mode contrast | Completed | 1 | 2026-12-28 |
| DAS-060 | Compact comparison and restore theme toggle | Completed | 3 | 2026-12-28 |
| DAS-061 | Stabilize extreme-count logistic scoring | Completed | 10 | 2026-12-28 |
| DAS-062 | Align geography preview and evaluator | Completed | 6 | 2026-12-29 |
| DAS-063 | Prepare placement report and demo | Completed | 6 | 2026-12-29 |
| DAS-064 | Package the local demo with Docker | Completed | 6 | 2026-12-29 |
| DAS-065 | Prepare Render deployment | Completed | 27 | 2026-12-29 |
| DAS-066 | Restore live model verification | Completed | 2 | 2026-12-29 |
| DAS-067 | Stabilize model insights and theme switching | Completed | 3 | 2026-12-29 |
| DAS-068 | Finalize the portfolio demo | Completed | 21 | 2026-12-29 |
| DAS-069 | Publish and verify portfolio release | Completed | 0 | 2026-12-29 |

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

## DAS-012 — Audit chronological cohorts and define split policy

- **Status:** Completed.
- **Date:** 2026-12-26
- **Why now:** The local PostgreSQL data is loaded and validated.
- **Why needed:** Prevent future labels and preprocessing statistics from leaking into training.
- **Result:** Documented candidate approval-time boundaries and label-maturity rules. Train and validation retain 60,454 and 11,195 mature labels respectively. Test outcomes remain reserved for final evaluation.
- **Feature files changed:** 1.

| File | Action | Reason |
|---|---|---|
| `docs/SPLIT_POLICY.md` | Added | Record boundaries, cohort counts, maturity assumptions and preprocessing rules. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Read-only PostgreSQL queries counted 66,476 training, 13,844 validation and 18,961 test approvals. Excluded 160 missing approvals. Training and validation maturity counts were checked against their cutoffs. No model fitting or database writes occurred. The extract snapshot time remains unverified.
- **Commit:** Pending commit.
- **Suggested commit:** `docs: define chronological split and label maturity policy`
- **Next task:** Implement and test a read-only SQL cohort extraction query using the documented boundaries.

## DAS-013 — Implement SQL cohort extraction

- **Status:** Completed.
- **Date:** 2026-12-26
- **Why now:** The chronological boundaries and maturity rules are documented.
- **Why needed:** Provide consistent order IDs and development labels for Python extraction.
- **Result:** Added a cohort view definition and synthetic SQL assertions. Missing approvals are excluded; labels are masked for immature and test orders.
- **Feature files changed:** 2.

| File | Action | Reason |
|---|---|---|
| `sql/06_cohorts.sql` | Added | Define approval-time cohorts and mature development labels. |
| `tests/integration/02_cohorts_test.sql` | Added | Assert boundary, maturity, missing-approval and test-label behavior. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** PostgreSQL 18.7 passed synthetic assertions. A temporary view over the real data returned 66,476 train, 13,844 validation and 18,961 test IDs with 60,454 / 11,195 / 0 exposed labels. All IDs were unique. Test outcomes were not inspected. The transaction was rolled back; the persistent view has not been installed.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: add chronological cohort SQL view and tests`
- **Next task:** Extract training-only features and audit missingness and outliers before fitting preprocessing.

## DAS-014 — Generate training EDA report and figures

- **Status:** Completed.
- **Date:** 2026-12-26.
- **Why now:** Chronological cohorts have been verified.
- **Why needed:** Understand training distributions and prepare evidence for preprocessing and presentations.
- **Result:** Generated an HTML report and five PNG figures from 60,454 mature training orders. No preprocessing was fitted and no validation or test outcomes were queried.
- **Feature files changed:** 8.

| File | Action | Reason |
|---|---|---|
| `src/dastak/analysis/training_eda.py` | Added | Read the training cohort and generate the report. |
| `tests/unit/test_training_eda.py` | Added | Test cohort guards, missing item totals and outlier summaries. |
| `docs/EDA/index.html` | Added | Present findings, tables and recommendations. |
| `docs/EDA/figures/labels.png` | Added | Show training label balance. |
| `docs/EDA/figures/monthly.png` | Added | Show mature training orders by approval month. |
| `docs/EDA/figures/missingness.png` | Added | Show feature missingness. |
| `docs/EDA/figures/distributions.png` | Added | Show item and monetary distributions. |
| `docs/EDA/figures/correlations.png` | Added | Show pairwise Pearson correlations. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Generated the report from a read-only PostgreSQL query. Pytest passed 14 tests and Ruff passed. The distribution figure was visually inspected. Training late rate was 5.97%. Item availability at approval remains unverified, and maturity filtering can bias the cohort.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: generate training EDA report and presentation figures`
- **Next task:** Design training-fitted preprocessing using the EDA findings and verify feature availability.

## DAS-015 — Implement training-fitted preprocessing

- **Status:** Completed.
- **Date:** 2026-12-26
- **Why now:** Training EDA identified skew and potential outliers.
- **Why needed:** Keep imputation and scaling consistent across cohorts without fitting on future data.
- **Result:** Added an unfitted numeric pipeline with median imputation, missing indicators and standardization. Item features are opt-in pending availability verification. No clipping or class balancing was applied.
- **Feature files changed:** 3.

| File | Action | Reason |
|---|---|---|
| `src/dastak/features/preprocessing.py` | Added | Build the numeric preprocessing pipeline with an explicit feature allowlist. |
| `tests/unit/test_preprocessing.py` | Added | Verify training statistics are reused, missing items and empty columns are handled. |
| `docs/PREPROCESSING.md` | Added | Document feature choices, transformations and usage. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Pytest passed 17 tests and Ruff passed after fixing import formatting. A read-only training-cohort fit transformed 60,454 approval-lag values to mean 0 and standard deviation 1. No validation or test data was fitted and no fitted artifact was saved.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: add leakage-safe numeric preprocessing pipeline`
- **Next task:** Add approval-time calendar features and a consistent cohort feature extractor before building the baseline model.

## DAS-016 — Add approval-time calendar features

- **Status:** Completed.
- **Date:** 2026-12-26.
- **Why now:** The baseline preprocessor previously used only approval lag.
- **Why needed:** Provide approval-time calendar signals for the baseline.
- **Result:** Added a feature builder for lag and cyclic hour/weekday values. The preprocessor now accepts all five approval features by default.
- **Feature files changed:** 5.

| File | Action | Reason |
|---|---|---|
| `src/dastak/features/engineering.py` | Added | Derive approval features from source timestamps. |
| `src/dastak/features/preprocessing.py` | Modified | Include the shared approval feature allowlist. |
| `tests/unit/test_engineering.py` | Added | Check cyclic boundaries and timestamp validation. |
| `tests/unit/test_preprocessing.py` | Modified | Test preprocessing with the expanded feature set. |
| `docs/PREPROCESSING.md` | Modified | Explain the features and their use. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Pytest passed 20 tests and Ruff passed. A read-only training-cohort check produced 60,454 rows and five finite scaled features. No validation or test outcomes were used.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: engineer cyclical approval-time features`
- **Next task:** Connect cohort extraction, feature engineering and preprocessing to a baseline training entry point.

## DAS-017 — Connect and run baseline training

- **Status:** Completed.
- **Date:** 2026-12-27.
- **Why now:** Feature engineering and preprocessing passed their checks.
- **Why needed:** Provide a runnable workflow connecting PostgreSQL cohorts to baseline model evaluation.
- **Result:** Trained logistic regression and a constant baseline on mature training orders, evaluated on validation and saved the fitted logistic pipeline locally. Test orders were excluded.
- **Feature files changed:** 6.

| File | Action | Reason |
|---|---|---|
| `src/dastak/data/cohorts.py` | Added | Read mature development cohorts in a read-only transaction. |
| `src/dastak/models/baseline.py` | Added | Compose feature engineering, preprocessing and baseline estimators. |
| `src/dastak/evaluation/metrics.py` | Added | Compute validation and daily review-capacity metrics. |
| `src/dastak/train.py` | Added | Coordinate training, validation and local artifact saving. |
| `tests/unit/test_baseline.py` | Added | Test cohort guards, model fitting and capacity ranking. |
| `docs/BASELINE_TRAINING.md` | Added | Document execution, assumptions and measured validation results. |

- **Generated local artifacts:** `artifacts/baseline/20261227T063105057941Z/logistic_pipeline.joblib` (fitted pipeline) and `artifacts/baseline/20261227T063105057941Z/validation_metrics.json` (run metrics). Both are ignored by Git.
- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Pytest passed 23 tests and Ruff passed after an import-format fix. The local run trained on 60,454 orders and evaluated 11,195 validation orders. Logistic average precision was 0.0295 versus 0.0248 for the constant baseline; capacity recall was 0.1511 at 20 reviews/day. The saved pipeline reloaded and predicted successfully with `PYTHONPATH=src`. The initial reload check lacked that setting and failed with `ModuleNotFoundError`.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: add runnable logistic baseline training workflow`
- **Next task:** Review validation ranking and calibration, then compare model or threshold choices using validation only.

## DAS-018 — Benchmark classifiers on validation

- **Status:** Completed.
- **Date:** 2026-12-27.
- **Why now:** The logistic baseline provides a verified reference.
- **Why needed:** Compare classifiers using the same temporal cohorts and review-capacity metrics.
- **Result:** Added a five-model benchmark. Logistic regression led on validation average precision and capacity recall in the first run. No test outcomes were queried.
- **Feature files changed:** 4.

| File | Action | Reason |
|---|---|---|
| `src/dastak/models/baseline.py` | Modified | Share pipeline construction across classifiers. |
| `src/dastak/benchmark.py` | Added | Fit candidates and save validation comparisons. |
| `tests/unit/test_benchmark.py` | Added | Test candidate setup, metrics and capacity guards. |
| `docs/BENCHMARKING.md` | Added | Document the experiment and measured results. |

- **Generated local artifacts:** `artifacts/benchmarks/20261227T070608814203Z/comparison.csv` (comparison table) and `artifacts/benchmarks/20261227T070608814203Z/comparison.json` (metrics and parameters). Both are ignored by Git.
- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Pytest passed 25 tests and Ruff passed. The five-model run used 60,454 training and 11,195 validation orders. Logistic average precision was 0.0295 and capacity recall 0.1511, versus 0.0275 and 0.1331 for random forest. The constant prior had the lowest Brier score. Results are subject to maturity-selection bias.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: benchmark classifiers with capacity-based validation metrics`
- **Next task:** Verify additional approval-time features and reassess ranking before tuning model complexity.

## DAS-019 — Audit promised lead and rerun benchmark

- **Status:** Completed.
- **Date:** 2026-12-27.
- **Why now:** The initial benchmark showed limited ranking signal.
- **Why needed:** Evaluate an additional feature with a documented approval-time availability assumption.
- **Result:** Added opt-in promised lead days and reran the same five classifiers. Logistic capacity recall rose from 0.1511 to 0.1583 in validation. Promise revision history is unavailable, and item timing remains unverified.
- **Feature files changed:** 11.

| File | Action | Reason |
|---|---|---|
| `src/dastak/features/engineering.py` | Modified | Derive promised calendar-day lead. |
| `src/dastak/features/preprocessing.py` | Modified | Allow the optional lead feature. |
| `src/dastak/models/baseline.py` | Modified | Select the matching feature builder and preprocessor. |
| `src/dastak/data/cohorts.py` | Modified | Extract the promised date for development orders. |
| `src/dastak/benchmark.py` | Modified | Add the opt-in benchmark flag and record its setting. |
| `tests/unit/test_engineering.py` | Modified | Test calendar-day lead and missing values. |
| `tests/unit/test_benchmark.py` | Modified | Test the extended benchmark path. |
| `docs/FEATURE_CONTRACT.md` | Modified | Record source evidence, training audit and assumptions. |
| `docs/PREPROCESSING.md` | Modified | Explain the optional feature. |
| `docs/BENCHMARKING.md` | Modified | Record the comparison and measured results. |
| `docs/DECISION_LOG.md` | Modified | Record the availability assumption and alternative. |

- **Generated local artifacts:** `artifacts/benchmarks/20261227T071046360521Z/comparison.csv` and `artifacts/benchmarks/20261227T071046360521Z/comparison.json` contain the extended-feature comparison. Both are ignored by Git.
- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Read-only training audit found no missing or negative promised leads among 60,454 orders. Pytest passed 27 tests and Ruff passed after an import-format fix. The benchmark used the same 11,195 mature validation orders. Test outcomes were not queried.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: benchmark promised delivery lead time`
- **Next task:** Review the small validation gain and decide whether to adopt the feature for the next baseline run.

## DAS-020 — Audit composition and geography availability

- **Status:** Completed.
- **Date:** 2026-12-27.
- **Why now:** Promised lead produced a small validation gain.
- **Why needed:** Establish whether composition and location features can be used at approval.
- **Result:** Audited training coverage and join cardinality. The extract lacks item creation, seller assignment and location revision history, so these features remain excluded.
- **Feature files changed:** 3.

| File | Action | Reason |
|---|---|---|
| `docs/GEOGRAPHY_AUDIT.md` | Added | Record coverage, timing limitations and reproducible checks. |
| `docs/FEATURE_CONTRACT.md` | Modified | Link audit evidence and feature restrictions. |
| `docs/DECISION_LOG.md` | Modified | Record the decision to defer these features. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Reproduced the read-only audit on 60,454 mature training orders and 69,094 item rows. Found 685 multi-seller orders and 39,505 orders with a known cross-state item. No validation or test outcomes were queried. No database tables were added and no model was refitted.
- **Commit:** Pending commit.
- **Suggested commit:** `docs: audit order composition and geography availability`
- **Next task:** Decide whether a documented snapshot assumption is acceptable for a separate exploratory experiment or obtain point-in-time evidence.

## DAS-021 — Diagnose label-maturity bias

- **Status:** Completed.
- **Date:** 2026-12-27.
- **Why now:** Validation had a lower mature late rate than training.
- **Why needed:** Quantify how delivery-based filtering changes class representation.
- **Result:** Retrospective known-label rates were 7.94% for train and 5.60% for validation. The maturity cutoffs reduced them to 5.97% and 2.48%. Validation retained 36.58% of known late orders and 85.16% of known on-time orders.
- **Feature files changed:** 8.

| File | Action | Reason |
|---|---|---|
| `src/dastak/analysis/label_maturity.py` | Added | Compute the read-only diagnostic and generate figures. |
| `tests/unit/test_label_maturity.py` | Added | Test cutoff and unknown-label handling. |
| `docs/EDA/label_maturity/index.html` | Added | Present the diagnostic findings. |
| `docs/EDA/label_maturity/summary.csv` | Added | Provide cohort-level counts and rates. |
| `docs/EDA/label_maturity/monthly_summary.csv` | Added | Provide monthly counts and rates. |
| `docs/EDA/label_maturity/figures/late_rates.png` | Added | Compare known and mature late rates. |
| `docs/EDA/label_maturity/figures/retention.png` | Added | Compare class-specific retention. |
| `docs/EDA/label_maturity/figures/monthly_rates.png` | Added | Show differences by approval month. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Generated the report from read-only train/validation approvals. Pytest passed 29 tests and Ruff passed. The retention figure was visually inspected. No test outcomes were queried, and no models or split policies were changed.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: add visual label-maturity bias audit`
- **Next task:** Design a fixed-follow-up evaluation policy and measure remaining censoring before further model tuning.

## DAS-022 — Audit fixed-follow-up windows

- **Status:** Completed.
- **Date:** 2026-12-27.
- **Why now:** The maturity audit showed unequal class retention.
- **Why needed:** Measure coverage with equal observation time before interpreting model results.
- **Result:** Compared 14-, 30- and 60-day windows. Recommend 30 days for a provisional sensitivity analysis. Only 161 validation orders have full 60-day follow-up under the current cutoff. Existing models and split policy remain unchanged.
- **Feature files changed:** 8.

| File | Action | Reason |
|---|---|---|
| `src/dastak/analysis/fixed_followup.py` | Added | Audit full follow-up and observed labels. |
| `tests/unit/test_fixed_followup.py` | Added | Test boundaries, censoring and period guards. |
| `docs/FOLLOWUP_POLICY.md` | Added | Define the proposed policy and tradeoffs. |
| `docs/DECISION_LOG.md` | Modified | Record the provisional decision. |
| `docs/EDA/fixed_followup/index.html` | Added | Present the visual audit. |
| `docs/EDA/fixed_followup/window_audit.csv` | Added | Record aggregate counts and coverage. |
| `docs/EDA/fixed_followup/figures/full_followup.png` | Added | Compare full-window availability. |
| `docs/EDA/fixed_followup/figures/label_coverage.png` | Added | Compare observed-label coverage. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Read-only PostgreSQL audit matched independent SQL counts. Pytest passed 31 tests and Ruff passed. The full-follow-up figure was visually inspected. No test outcomes were queried.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: audit equal-follow-up evaluation windows`
- **Next task:** Run a separate 30-day sensitivity benchmark and compare its cohort coverage with the existing benchmark.

## DAS-023 — Run 30-day sensitivity benchmark

- **Status:** Completed.
- **Date:** 2026-12-27.
- **Why now:** The follow-up audit identified 30 days as a feasible sensitivity window.
- **Why needed:** Compare the existing policy and a fixed subset while separating training changes from validation-population changes.
- **Result:** Ran five classifiers across three scenarios. On the same fixed validation rows, logistic capacity recall was 17.61% with original training and 8.45% with fixed training. Histogram gradient boosting led the fixed-policy run at 16.20%.
- **Feature files changed:** 5.

| File | Action | Reason |
|---|---|---|
| `src/dastak/data/cohorts.py` | Modified | Expose delivery time for eligibility filtering and share cutoffs. |
| `src/dastak/analysis/label_maturity.py` | Modified | Reuse the shared cutoff definitions. |
| `src/dastak/sensitivity.py` | Added | Run the three-policy comparison and save results. |
| `tests/unit/test_sensitivity.py` | Added | Check follow-up boundaries and shared validation construction. |
| `docs/SENSITIVITY_30D.md` | Added | Record cohorts, results and limitations. |

- **Generated local artifacts:** `artifacts/sensitivity/20261227T085617611533Z/comparison.csv` and `artifacts/sensitivity/20261227T085617611533Z/comparison.json` contain all metrics and parameters. Both are ignored by Git.
- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Pytest passed 33 tests and Ruff passed after an import-style fix. All 15 fits completed on read-only development data. Fixed validation contained 6,792 orders and 142 late labels. Test outcomes were not queried.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: compare fixed-follow-up sensitivity benchmarks`
- **Next task:** Review the target and operational evaluation population before selecting a model. The fixed subset excludes orders delivered outside the window.

## DAS-024 — Define full-queue evaluation and audit coverage

- **Status:** Completed.
- **Date:** 2026-12-27.
- **Why now:** Sensitivity runs showed that outcome filtering changes the evaluation population.
- **Why needed:** Measure review capacity across all approvals and disclose missing outcomes.
- **Result:** Defined a provisional daily 20-slot queue. Validation has 11,180 known outcomes among 13,844 approvals and 1,160 available review slots. No model scores were evaluated on the full queue.
- **Feature files changed:** 8.

| File | Action | Reason |
|---|---|---|
| `src/dastak/evaluation/queue.py` | Added | Select daily reviews with deterministic ties. |
| `src/dastak/analysis/operational_coverage.py` | Added | Audit development outcome coverage read-only and generate the report. |
| `tests/unit/test_operational_queue.py` | Added | Test selection, ties and invalid inputs. |
| `docs/OPERATIONAL_EVALUATION.md` | Added | Define the queue, metrics and limitations. |
| `docs/DECISION_LOG.md` | Modified | Record the provisional evaluation decision and alternative. |
| `docs/EDA/operational_queue/index.html` | Added | Present the coverage audit. |
| `docs/EDA/operational_queue/coverage.csv` | Added | Preserve aggregate counts. |
| `docs/EDA/operational_queue/figures/coverage.png` | Added | Visualize outcome coverage. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Read-only PostgreSQL audit completed. Pytest passed 41 tests, Ruff and `git diff --check` passed, and the figure was visually inspected. No test outcomes were queried and no model was retrained.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: define full-queue operational evaluation policy`
- **Next task:** Evaluate validation scores across all approvals, reporting selected-label coverage and conditional metrics before model selection.

## DAS-025 — Benchmark the full validation queue

- **Status:** Completed.
- **Date:** 2026-12-27.
- **Why now:** DAS-024 established the queue and outcome-coverage policy.
- **Why needed:** Compare candidates under the actual daily review budget across all validation approvals.
- **Result:** Logistic selected 40 known late orders in 1,160 slots, leading the five candidates. The constant prior had the lowest known-outcome Brier score. Logistic remains provisional.
- **Feature files changed:** 10.

| File | Action | Reason |
|---|---|---|
| `src/dastak/data/cohorts.py` | Modified | Extract valid mature training rows and all validation approvals read-only. |
| `src/dastak/evaluation/full_queue.py` | Added | Calculate coverage and conditional metrics after queue selection. |
| `src/dastak/full_queue_benchmark.py` | Added | Fit candidates on training and generate aggregate reports. |
| `tests/unit/test_full_queue_benchmark.py` | Added | Test missing outcomes, selection and split guards. |
| `docs/FULL_QUEUE_BENCHMARK.md` | Added | Explain methods, results and limitations. |
| `docs/DECISION_LOG.md` | Modified | Record the provisional candidate choice. |
| `docs/experiments/full_queue_025/index.html` | Added | Present the visual comparison. |
| `docs/experiments/full_queue_025/comparison.csv` | Added | Preserve aggregate metrics. |
| `docs/experiments/full_queue_025/comparison.json` | Added | Record metrics, parameters and versions. |
| `docs/experiments/full_queue_025/comparison.png` | Added | Visualize observed yield and conditional recall. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Read-only PostgreSQL extraction and five training runs completed. Pytest passed 45 tests and Ruff passed. The chart was visually inspected. No final test outcomes were queried.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: benchmark models on the full validation queue`
- **Next task:** Analyze validation calibration and error slices for the provisional candidate before freezing the model and final evaluation policy.

## DAS-026 — Analyze validation calibration and errors

- **Status:** Completed.
- **Date:** 2026-12-27.
- **Why now:** Logistic led the full-queue ranking comparison.
- **Why needed:** Check probability reliability and identify missed late orders before freezing the model.
- **Result:** Logistic averaged 6.27% risk against 2.49% late among known outcomes. At 0.5 it found no known late orders; daily ranking found 40. No calibrator was fitted.
- **Feature files changed:** 11.

| File | Action | Reason |
|---|---|---|
| `src/dastak/evaluation/calibration.py` | Added | Compute probability bins and full-queue error slices. |
| `src/dastak/calibration_analysis.py` | Added | Fit fixed training models and produce validation diagnostics. |
| `tests/unit/test_calibration.py` | Added | Test unknown outcomes, slicing and model diagnostics. |
| `docs/CALIBRATION_ANALYSIS.md` | Added | Explain findings and limitations. |
| `docs/DECISION_LOG.md` | Modified | Record provisional ranking use and calibration deferral. |
| `docs/experiments/calibration_026/index.html` | Added | Present the visual diagnostics. |
| `docs/experiments/calibration_026/calibration.png` | Added | Plot reliability and bin sizes. |
| `docs/experiments/calibration_026/overall.csv` | Added | Preserve overall metrics. |
| `docs/experiments/calibration_026/probability_bins.csv` | Added | Preserve reliability-bin metrics. |
| `docs/experiments/calibration_026/error_slices.csv` | Added | Preserve slice-level errors and coverage. |
| `docs/experiments/calibration_026/metadata.json` | Added | Record cutoffs, settings and versions. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Read-only PostgreSQL extraction and both model fits completed. Pytest passed 48 tests, Ruff and `git diff --check` passed, and the chart was visually inspected. No test outcomes were queried.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: analyze validation calibration and error slices`
- **Next task:** Freeze the candidate, feature and evaluation policy and create a versioned model artifact before opening the final holdout.

## DAS-027 — Freeze logistic model and evaluation policy

- **Status:** Completed.
- **Date:** 2026-12-27.
- **Why now:** Validation selected logistic for ranking and identified calibration limits.
- **Why needed:** Lock the model and rules before opening the holdout.
- **Result:** Trained and saved `dastak-logistic-v1` on 60,442 valid training orders. The local manifest records policy, source and model hashes, versions and training fingerprint.
- **Feature files changed:** 6.

| File | Action | Reason |
|---|---|---|
| `src/dastak/data/cohorts.py` | Modified | Add read-only training and holdout queries with fixed boundaries. |
| `src/dastak/models/frozen.py` | Added | Fit, save and verify the versioned pipeline and policy. |
| `src/dastak/freeze_model.py` | Added | Provide the training-only freeze command. |
| `tests/unit/test_frozen_evaluation.py` | Added | Test artifact integrity, boundaries and holdout guards. |
| `docs/FROZEN_MODEL_POLICY.md` | Added | Record frozen inputs, cutoff and evaluation rules. |
| `docs/DECISION_LOG.md` | Modified | Explain the training-only fit and cutoff choice. |

- **Local ignored artifacts:** `artifacts/models/dastak_logistic_v1/pipeline.joblib` contains the fitted pipeline. `artifacts/models/dastak_logistic_v1/manifest.json` records its integrity and provenance.
- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Pytest passed 52 tests and Ruff passed. The read-only training query and artifact creation succeeded. Holdout outcomes had not been queried at freeze time.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: freeze logistic model and evaluation policy`
- **Next task:** DAS-028 evaluates the verified frozen artifact once on the held-out period.

## DAS-028 — Evaluate the frozen model on the holdout

- **Status:** Completed.
- **Date:** 2026-12-27.
- **Why now:** DAS-027 froze the model and evaluation rules.
- **Why needed:** Measure performance on a later period without tuning against it.
- **Result:** Logistic selected 90 known late orders in 1,725 reviews, versus 35 for the prior baseline. Conditional recall was 13.45%. Scores remain imperfectly calibrated.
- **Feature files changed:** 10.

| File | Action | Reason |
|---|---|---|
| `src/dastak/evaluate_holdout.py` | Added | Verify the frozen artifact and evaluate the holdout. |
| `tests/unit/test_holdout_report.py` | Added | Test aggregate reporting and overwrite protection. |
| `docs/MODEL_CARD.md` | Modified | Replace the template with measured results, coefficients and limitations. |
| `docs/ROADMAP.md` | Modified | Record the completed ML milestone. |
| `docs/experiments/holdout_028/index.html` | Added | Present held-out results. |
| `docs/experiments/holdout_028/metrics.csv` | Added | Preserve aggregate evaluation metrics. |
| `docs/experiments/holdout_028/evaluation.json` | Added | Record metrics and frozen model identity. |
| `docs/experiments/holdout_028/probability_bins.csv` | Added | Preserve calibration diagnostics. |
| `docs/experiments/holdout_028/error_slices.csv` | Added | Preserve slice-level diagnostics. |
| `docs/experiments/holdout_028/holdout.png` | Added | Compare queue yield and recall visually. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** One read-only held-out evaluation completed after artifact verification. The chart was visually inspected. Pytest passed 53 tests, Ruff and `git diff --check` passed. No holdout tuning was performed.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: evaluate frozen logistic model on held-out orders`
- **Next task:** Build the FastAPI prediction endpoint around the verified model artifact.

## DAS-029 — Write the ML pipeline learning guide

- **Status:** Completed.
- **Date:** 2026-12-27.
- **Why now:** The developer requested a detailed study guide after the ML milestone.
- **Why needed:** Connect the database, extraction, training and inference concepts with practice questions.
- **Result:** Added a topic-by-topic guide with system and entity relationship diagrams, code examples, measured results and questions after each topic.
- **Feature files changed:** 1.

| File | Action | Reason |
|---|---|---|
| `docs/ML_PIPELINE_GUIDE.md` | Added | Explain the implemented pipeline and provide topic-specific practice. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Checked against SQL, Python sources and model card. All 19 local links resolved, code fences were balanced and `git diff --check` passed. No model was retrained or holdout queried. Runtime tests were not needed for this documentation-only task.
- **Commit:** Pending commit.
- **Suggested commit:** `docs: add detailed ML pipeline learning guide`
- **Next task:** Build the FastAPI prediction endpoint after approval to expose the frozen model to applications.

## DAS-030 — Build the FastAPI prediction service

- **Status:** Completed.
- **Date:** 2026-12-28.
- **Why now:** The frozen model is ready for application integration.
- **Why needed:** Provide validated HTTP predictions with model identity and readiness checks.
- **Result:** Added `/health` and `/predict`. The service verifies and loads the local pipeline once at startup, returns a ranking score and rejects invalid inputs.
- **Feature files changed:** 7.

| File | Action | Reason |
|---|---|---|
| `api/main.py` | Added | Define the FastAPI lifespan, routes and readiness response. |
| `api/schemas.py` | Added | Validate timestamps and define response models. |
| `api/prediction.py` | Added | Load the trusted pipeline and score validated inputs. |
| `tests/unit/test_api.py` | Added | Test successful requests, validation and unavailable models. |
| `pytest.ini` | Added | Resolve the source package during test discovery. |
| `docs/API_GUIDE.md` | Added | Document startup, requests and limitations. |
| `docs/ROADMAP.md` | Modified | Mark the API schema and error handling milestone complete. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Pytest passed 56 tests, Ruff passed and `git diff --check` passed. A TestClient smoke check loaded the actual local artifact and returned HTTP 200 for health and prediction. No database query or model training was needed.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: add FastAPI prediction service`
- **Next task:** Build a Streamlit dashboard that calls the API so users can explore predictions.

## DAS-031 — Build and launch the Streamlit explorer

- **Status:** Completed.
- **Date:** 2026-12-28.
- **Why now:** The prediction API is ready for an interactive interface.
- **Why needed:** Let users enter approval-time details and inspect ranking scores.
- **Result:** Built a Streamlit single-order explorer with API readiness, input validation, score display and model version. Launched both services on localhost and verified a browser prediction.
- **Feature files changed:** 5.

| File | Action | Reason |
|---|---|---|
| `dashboard/app.py` | Added | Render the order form, service status and score. |
| `dashboard/api_client.py` | Added | Call the prediction API with timeouts and error handling. |
| `tests/unit/test_dashboard.py` | Added | Test the client and simulated Streamlit form. |
| `docs/DASHBOARD_GUIDE.md` | Added | Explain startup, behavior and practice questions. |
| `docs/ROADMAP.md` | Modified | Record the explorer and remaining dashboard work. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Pytest passed 59 tests, Ruff and `git diff --check` passed. Both local services reported ready. The browser displayed the dashboard and a successful prediction. No model retraining or database changes were made.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: add Streamlit order risk explorer`
- **Next task:** Add a daily review queue so users can compare multiple orders by score.

---

## DAS-032 — Simplify the dashboard prediction view

- **Status:** Completed.
- **Date:** 2026-12-28.
- **Why now:** The explorer needs a compact layout for everyday use.
- **Why needed:** Keep order inputs and prediction interpretation visible together.
- **Result:** Removed the sidebar, compacted the form and displayed class, estimated probabilities and the How to use note after prediction.
- **Feature files changed:** 3.

| File | Action | Reason |
|---|---|---|
| `dashboard/app.py` | Modified | Compact the layout and clarify prediction output. |
| `tests/unit/test_dashboard.py` | Modified | Verify both class messages, probability display and absence of sidebar content. |
| `docs/DASHBOARD_GUIDE.md` | Modified | Describe the new layout and score interpretation. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Pytest passed 60 tests, Ruff and `git diff --check` passed. The local browser showed a successful prediction and both panels within the visible desktop viewport.
- **Limitation:** Smaller screens may scroll. Probability estimates remain uncalibrated.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: simplify dashboard prediction view`
- **Next task:** Build a daily review queue so users can compare orders by risk.

---

## DAS-033 — Copy review dashboard and add light theme

- **Status:** Completed.
- **Date:** 2026-12-28.
- **Why now:** The developer supplied a replacement review dashboard and theme.
- **Why needed:** Present order scores and a session-based review queue in the requested light theme.
- **Result:** Copied the supplied app unchanged and added the root Streamlit configuration.
- **Feature files changed:** 4.

| File | Action | Reason |
|---|---|---|
| `dashboard/app.py` | Modified | Copy the supplied order review workspace verbatim. |
| `.streamlit/config.toml` | Added | Set the requested light theme and minimal toolbar. |
| `tests/unit/test_dashboard.py` | Modified | Test scoring and queue ranking in the supplied interface. |
| `docs/DASHBOARD_GUIDE.md` | Modified | Document the session queue and score interpretation. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** The source and destination SHA-256 hashes match. Pytest passed 59 tests, Ruff passed and `git diff --check` passed. The new theme was not verified in a browser.
- **Limitation:** The queue is session-local. Restart Streamlit to load the configuration if it is already running.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: add order review workspace and light theme`
- **Next task:** Verify the updated dashboard in a browser to check the theme and review workflow.

---

## DAS-034 — Add CSV scoring, queue controls and theme toggle

- **Status:** Completed.
- **Date:** 2026-12-28.
- **Why now:** The order review workspace needs batch input and compact controls.
- **Why needed:** Score multiple orders and compare daily priorities within one desktop view.
- **Result:** Added CSV scoring with row errors, a right-side queue toggle, Top N selection, pagination and session light/dark styling.
- **Feature files changed:** 7.

| File | Action | Reason |
|---|---|---|
| `dashboard/app.py` | Modified | Render compact controls, themes, CSV input and the optional queue. |
| `dashboard/queue.py` | Added | Validate and score rows, merge references and rank daily orders. |
| `tests/unit/test_dashboard.py` | Modified | Verify the interface and toggles. |
| `tests/unit/test_dashboard_queue.py` | Added | Test CSV validation, partial failures, ties and capacity. |
| `tests/fixtures/dashboard_orders.csv` | Added | Provide synthetic valid and invalid batch examples. |
| `docs/DASHBOARD_GUIDE.md` | Modified | Explain CSV format, themes, ranking and session limits. |
| `docs/ROADMAP.md` | Modified | Record available queue features and remaining reporting work. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Pytest passed 62 tests, Ruff and `git diff --check` passed. Browser checks exercised both themes, the queue toggle, Top N and a synthetic CSV with two successes and one invalid row. The tested 774 × 686 viewport fit the populated view without page scrolling.
- **Limitation:** Narrow screens or expanded errors may scroll. Scores are uncalibrated, and the queue is session-local. Batch requests run sequentially.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: add CSV scoring and compact review controls`
- **Next task:** Add aggregate review metrics and order explanations to complete the dashboard reporting scope.

---

## DAS-035 — Expand the review workspace

- **Status:** Completed.
- **Date:** 2026-12-28.
- **Why now:** The sidebar limits order detail and filtering.
- **Why needed:** Let reviewers inspect individual orders in a focused workspace.
- **Result:** Added a right-edge pin, blurred review dialog, filters, search, order navigation and compact theme control. Area is optional metadata.
- **Feature files changed:** 6.

| File | Action | Reason |
|---|---|---|
| `dashboard/app.py` | Modified | Render the expanded dialog, detail card, controls and smaller theme button. |
| `dashboard/queue.py` | Modified | Store area and timestamps, filter daily ranks and interpret scores. |
| `tests/unit/test_dashboard.py` | Modified | Exercise dialog navigation and closing. |
| `tests/unit/test_dashboard_queue.py` | Modified | Verify filters, class threshold and metadata isolation. |
| `tests/fixtures/dashboard_orders.csv` | Modified | Add synthetic area values. |
| `docs/DASHBOARD_GUIDE.md` | Modified | Explain the workspace and optional CSV area. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Pytest passed 63 tests, Ruff and `git diff --check` passed. Browser checks verified the dialog, navigation, search, area filter and both themes.
- **Limitation:** Probability estimates remain uncalibrated. The 0.5 class threshold is informational. Smaller screens may scroll.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: expand review workspace with filters and order details`
- **Next task:** Add aggregate review metrics to summarize queue coverage and priorities.

---

## DAS-036 — Copy the polished dashboard and glass theme

- **Status:** Completed.
- **Date:** 2026-12-28.
- **Why now:** The developer supplied a polished dashboard and theme.
- **Why needed:** Separate styling from the workspace and provide the requested glass layout.
- **Result:** Copied both supplied files unchanged. The queue module was left untouched.
- **Feature files changed:** 2.

| File | Action | Reason |
|---|---|---|
| `dashboard/app.py` | Modified | Use the supplied compact workspace and glass controls. |
| `dashboard/theme.py` | Added | Provide the supplied theme, cursor and responsive styles. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Both file hashes match the supplied attachments. The `dashboard/queue.py` hash was unchanged. Pytest passed 63 tests, Ruff and `git diff --check` passed. Browser checks covered the desktop breakpoint, scoring, the dialog and dark mode.
- **Limitation:** Desktop overflow is hidden by the supplied CSS. Unusually long content, browser zoom or errors may require a scrolling fallback.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: add glass dashboard theme and compact layout`
- **Next task:** Check overflow with long messages and browser zoom to preserve access to controls.

---

## DAS-037 - Streamline dashboard and paginate review queue

- **Status:** Completed.
- **Date:** 2026-12-28.
- **Why now:** The developer reported crowded layouts, slow loading and a one-order queue.
- **Why needed:** Make review work easier to scan and navigate on wide screens.
- **Result:** Widen the layout, slide the queue in from the right, simplify visual effects and show multiple orders per page.
- **Feature files changed:** 6.

| File | Action | Reason |
|---|---|---|
| `dashboard/app.py` | Modified | Render a paginated order table with expandable details. |
| `dashboard/theme.py` | Modified | Widen responsive layout, add entrance animation and refine the borderless cursor. |
| `dashboard/queue.py` | Modified | Group daily ranks efficiently and add bounded pagination. |
| `tests/unit/test_dashboard.py` | Modified | Verify table rendering and page navigation. |
| `tests/unit/test_dashboard_queue.py` | Modified | Cover pagination boundaries. |
| `docs/DASHBOARD_GUIDE.md` | Modified | Document the updated queue controls. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`.
- **Verification:** 64 pytest tests passed, Ruff passed and git diff --check passed. Browser checks at 1917 x 917 verified a multi-order table and navigation to the next page.
- **Limitation:** Loading latency was not benchmarked. CSV scoring still makes sequential API requests. Animation respects reduced-motion preferences.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: paginate review queue and streamline dashboard styling`
- **Next task:** Profile large CSV scoring to identify remaining latency.

---

## DAS-038 - Inspect all raw Olist tables

- **Status:** Completed.
- **Date:** 2026-12-28.
- **Why now:** Assess whether the raw data supports logistics-aware predictions.
- **Why needed:** Distinguish available geography and product fields from unverified or future information.
- **Result:** Inspected all nine raw CSV schemas, null counts, key relationships and geographic coverage in memory. Checked order-level seller mapping and promised lead distribution.
- **Feature files changed:** 0. Read-only analysis; no feature files changed.
- **Related files:** `data/raw/`.
- **Tracking update:** `docs/DEVELOPMENT_LOG.md`.
- **Verification:** Read all nine CSVs with pandas; checked foreign-key matches, coordinate bounds and order-seller joins. 98,173 of 98,666 orders with items mapped all seller and customer prefixes to coordinate medians. No automated tests were run for this exploratory inspection.
- **Limitation:** Seller locations are postal-prefix proxies. Point-in-time availability, road distance and actual warehouse locations remain unverified.
- **Commit:** Pending commit.
- **Suggested commit:** `docs: record raw dataset availability audit`
- **Next task:** Audit point-in-time feature availability before a distance-aware experiment.

---

## DAS-039 - Prepare experimental logistics training data

- **Status:** Completed.
- **Date:** 2026-12-28.
- **Why now:** The raw audit identified geographic and product candidates.
- **Why needed:** Prepare reproducible order-level inputs for model comparisons.
- **Result:** Loaded an additive local PostgreSQL snapshot, created feature views and prepared training-fitted matrices. No classifier was trained.
- **Feature files changed:** 10.

| File | Action | Reason |
|---|---|---|
| `sql/07_logistics_schema.sql` | Added | Define additive raw snapshot tables. |
| `sql/08_logistics_features.sql` | Added | Aggregate ZIP coordinates and order features. |
| `src/dastak/data/load_logistics.py` | Added | Load and verify the snapshot atomically. |
| `src/dastak/data/prepare_logistics.py` | Added | Prepare chronological matrices and metadata. |
| `src/dastak/features/logistics.py` | Added | Define feature allowlists and preprocessing. |
| `tests/unit/test_logistics_features.py` | Added | Test feature boundaries and train-only fitting. |
| `tests/integration/03_logistics_quality.sql` | Added | Check order counts, item totals and geography. |
| `docs/LOGISTICS_DATASET.md` | Added | Explain preparation, limitations and commands. |
| `docs/FEATURE_CONTRACT.md` | Modified | Mark the snapshot as experimental. |
| `docs/DECISION_LOG.md` | Modified | Record the separate schema decision. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`.
- **Verification:** Loaded the local snapshot and verified a repeat load. SQL quality checks returned zero errors. Prepared and reloaded 60,442 training rows and 13,844 validation rows with 117 features. Validation has 11,180 known labels. Ruff and git diff --check passed. Pytest: 66 passed, one unrelated dashboard test failed because it expects d-queue-table while the existing app uses d-table.
- **Limitation:** Seller assignment and product timing are unverified. The prepared matrices are for experimental use. Raw payments and reviews were excluded.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: prepare logistics feature dataset and preprocessing`
- **Next task:** Compare baseline and tree models on the prepared validation cohort.

---

## DAS-040 - Build leakage-aware training pipelines

- **Status:** Completed.
- **Date:** 2026-12-28.
- **Why now:** DAS-039 prepared the experimental logistics snapshot.
- **Why needed:** Model candidates need consistent, fold-fitted preprocessing and maturity checks.
- **Result:** Built scaled and tree pipelines, temporal fold helpers and quality reports. Prepared training and validation artifacts without fitting a classifier.
- **Feature files changed:** 5.

| File | Action | Reason |
|---|---|---|
| `src/dastak/features/training_pipeline.py` | Added | Build cloneable feature, clipping, imputation, encoding and scaling steps. |
| `src/dastak/data/prepare_training_pipeline.py` | Added | Split by maturity, prepare profiles and report data quality. |
| `tests/unit/test_training_pipeline.py` | Added | Test leakage boundaries, clipping and temporal folds. |
| `docs/TRAINING_PIPELINE.md` | Added | Explain preprocessing and training usage. |
| `docs/DECISION_LOG.md` | Modified | Record scaling and outlier policy. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`.
- **Verification:** Prepared and reloaded 60,442 training and 13,844 validation rows, each with 123 features per profile. Matrix values matched the fitted pipelines and were finite. Eight new tests passed. Full pytest: 74 passed and one pre-existing dashboard test failed on a table-class mismatch. Ruff and git diff --check passed.
- **Limitation:** Seller and product snapshot timing remains unverified. Label availability uses delivery time as a proxy. Valid extreme rows are retained with selected values capped.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: build leakage-aware training preprocessing pipelines`
- **Next task:** DAS-041 - Train and compare models using raw inputs and fold-fitted pipelines.

---

## DAS-041 - Train and compare logistics models

- **Status:** Completed.
- **Date:** 2026-12-28.
- **Why now:** The training pipelines and chronological inputs are ready.
- **Why needed:** Identify a strong candidate for the daily review queue.
- **Result:** Trained logistic regression, Random Forest, histogram gradient boosting and MLP. Compared against a constant prior and frozen time-only model.
- **Feature files changed:** 4.

| File | Action | Reason |
|---|---|---|
| `src/dastak/benchmark_logistics.py` | Added | Train candidates, validate inputs and save reproducible metrics. |
| `tests/unit/test_logistics_benchmark.py` | Added | Check candidate profiles and input maturity. |
| `docs/LOGISTICS_BENCHMARK.md` | Added | Report results, reproduction and limitations. |
| `docs/DECISION_LOG.md` | Modified | Record the provisional model recommendation. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`.
- **Verification:** Saved pipelines reproduced sample predictions and all saved scores reproduced queue metrics. Two new tests passed. Full pytest: 76 passed, one pre-existing dashboard table-class test failed. Ruff and git diff --check passed.
- **Limitation:** Validation was reused, 2,664 outcomes are unknown, and seller/product timing remains unverified. MLP reached its 40-epoch limit. No model was deployed.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: benchmark logistics models on the validation queue`
- **Next task:** Run feature ablations and calibration diagnostics before freezing a candidate.

---

## DAS-042 - Diagnose logistics features and calibration

- **Status:** Completed.
- **Date:** 2026-12-28.
- **Why now:** The initial logistics model improved validation ranking.
- **Why needed:** Separate feature contributions and assess score reliability.
- **Result:** Compared six feature sets, tested temporal sigmoid calibration and audited outcome coverage. Saved an experimental geography candidate.
- **Feature files changed:** 4.

| File | Action | Reason |
|---|---|---|
| `src/dastak/diagnose_logistics.py` | Added | Run ablations, paired day bootstrap and calibration diagnostics. |
| `tests/unit/test_logistics_diagnostics.py` | Added | Test feature exclusion, bootstrap and calibration boundaries. |
| `docs/LOGISTICS_DIAGNOSTICS.md` | Added | Record measured results and availability limits. |
| `docs/DECISION_LOG.md` | Modified | Record the provisional geography candidate decision. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`.
- **Verification:** Three targeted tests and Ruff passed. Diagnostics ran on the development cohorts. Time plus geography found 90 known late orders across 1,160 slots. The full model found 87.
- **Limitation:** Seller assignment timing is unverified. Calibration was tested on the full model, and no independent fresh dataset was available for final freezing.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: diagnose logistics feature contributions and calibration`
- **Next task:** Build an explicitly experimental dashboard preview for the geography candidate.

---

## DAS-043 - Build experimental logistics dashboard

- **Status:** Completed.
- **Date:** 2026-12-28.
- **Why now:** DAS-042 identified a promising geography candidate.
- **Why needed:** Demonstrate the new inputs and review workflow locally.
- **Result:** Added an experimental Streamlit workspace with assessment, CSV scoring, queue and model insights.
- **Feature files changed:** 4.

| File | Action | Reason |
|---|---|---|
| `dashboard/logistics_preview.py` | Added | Validate inputs, calculate ZIP distances and rank orders. |
| `dashboard/logistics_app.py` | Added | Present the local experimental workspace. |
| `tests/unit/test_logistics_preview.py` | Added | Test geographic inputs and queue behavior. |
| `docs/LOGISTICS_DASHBOARD.md` | Added | Explain launch steps and limitations. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`.
- **Verification:** Assessment, queue and insights passed Streamlit smoke checks. The preview started on port 8502. Full pytest: 82 passed and one pre-existing dashboard test failed on a table-class mismatch. Ruff and git diff --check passed.
- **Limitation:** Single-seller preview, unverified seller timing and uncalibrated scores. The production API and existing dashboard are unchanged.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: add experimental logistics dashboard`
- **Next task:** Obtain independent evaluation data and approval-time source evidence.

---

## DAS-044 - Freeze independently evaluated candidate

- **Status:** Blocked.
- **Date:** 2026-12-28.
- **Why now:** The user requested final freezing after independent evaluation.
- **Why needed:** Reused validation results cannot establish independent performance.
- **Result:** No fresh independent dataset or seller-assignment timestamps were available. No production freeze or deployment was performed.
- **Feature files changed:** 0. Only this tracking entry was added.
- **Related unchanged files:** `docs/LOGISTICS_DIAGNOSTICS.md`, `docs/LOGISTICS_DASHBOARD.md`.
- **Tracking update:** `docs/DEVELOPMENT_LOG.md`.
- **Verification:** Existing data inventory and feature contract reviewed. Independent evaluation was unavailable.
- **Commit:** Pending commit.
- **Next task:** Evaluate on a genuinely independent period and verify point-in-time feature availability.

---

## DAS-045 - Launch logistics dashboard

- **Status:** Completed.
- **Date:** 2026-12-28.
- **Why now:** The developer requested the dashboard be run.
- **Why needed:** Make the existing geography preview accessible locally.
- **Result:** Started the existing Streamlit preview at http://127.0.0.1:8510.
- **Feature files changed:** 0. The existing dashboard was reused.
- **Related unchanged files:** `dashboard/logistics_app.py`, `dashboard/logistics_preview.py`.
- **Tracking update:** `docs/DEVELOPMENT_LOG.md`.
- **Verification:** Port 8502 was unavailable. Port 8510 returned HTTP 200 and
  the Streamlit health response `ok`.
- **Commit:** Pending commit.
- **Suggested commit:** `docs: record logistics dashboard launch`
- **Next task:** Verify approval-time seller availability before production promotion.

---

## DAS-046 - Unify logistics order workspace

- **Status:** Completed.
- **Date:** 2026-12-28
- **Why now:** The developer requested one app for all available order inputs and review functions.
- **Why needed:** Keep scoring, batch input, model selection and queue review in one workspace.
- **Result:** Unified itemized entry, CSV scoring, model selection, paginated review queue, filters, export and model insights at the existing preview entrypoint.
- **Feature files changed:** 5.

| File | Action | Reason |
|---|---|---|
| `dashboard/logistics_app.py` | Modified | Combine the order form, batch scoring and queue in one app. |
| `dashboard/unified_orders.py` | Added | Validate and aggregate item inputs, parse CSV and score orders. |
| `dashboard/unified_models.py` | Added | Load the available local model candidates consistently. |
| `tests/unit/test_unified_orders.py` | Added | Test aggregation, validation and CSV scoring. |
| `docs/LOGISTICS_DASHBOARD.md` | Modified | Document launch, fields, CSV format and limitations. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`.
- **Verification:** Six targeted tests passed. Streamlit smoke checks covered model switching, queue and insights. All six saved models scored a synthetic order. Full pytest had 85 passed and one pre-existing legacy dashboard table-class mismatch. Ruff and git diff --check passed.
- **Limitation:** Research preview with model-dependent inputs and uncalibrated scores. The legacy dashboard and API remain unchanged.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: unify logistics scoring and review workspace`
- **Next task:** Verify seller availability at approval and evaluate on independent data before production promotion.

---

## DAS-047 - Consolidate unified workspace and remove legacy files

- **Status:** Completed.
- **Date:** 2026-12-28.
- **Why now:** The unified workspace supersedes the separate time-only dashboard and API.
- **Why needed:** Keep one launch path and remove the unused v2 snapshot.
- **Result:** Consolidated current guidance, retired the legacy interface and v2 preparation entrypoint, and preserved active models, raw sources and distinct experiment evidence.
- **Feature files changed:** 29. Six generated data files were also removed.

| File | Action | Reason |
|---|---|---|
| `AGENTS.md` | Modified | Align workspace guidance with the current architecture. |
| `README.md` | Modified | Replace scaffold setup with the unified launch and verification steps. |
| `docs/ARCHITECTURE.md` | Modified | Describe direct local scoring and the data flow. |
| `docs/DECISION_LOG.md` | Modified | Record the consolidation decision and alternative. |
| `docs/FEATURE_CONTRACT.md` | Modified | Clarify experimental feature availability. |
| `docs/ML_PIPELINE_GUIDE.md` | Modified | Identify the historical baseline guide and link current workflows. |
| `docs/MODEL_CARD.md` | Modified | Remove obsolete API performance wording. |
| `docs/ROADMAP.md` | Modified | Record completed work and remaining research milestones. |
| `docs/LOGISTICS_DATASET.md` | Modified | Document the active v3 snapshot and preparation. |
| `docs/LOGISTICS_DASHBOARD.md` | Modified | Document local model and ZIP requirements. |
| `docs/LOGISTICS_BENCHMARK.md` | Modified | Describe local candidate use. |
| `notebooks/README.md` | Modified | Point to the active package and pipeline. |
| `sql/README.md` | Modified | Align SQL guidance with the current schema. |
| `requirements.txt` | Modified | Remove direct legacy API and HTTP client dependencies. |
| `tests/unit/test_logistics_features.py` | Modified | Test the current training pipeline instead of v2 preparation. |
| `dashboard/app.py` | Deleted | Retire the separate time-only dashboard. |
| `dashboard/api_client.py` | Deleted | Remove the unused HTTP client. |
| `dashboard/queue.py` | Deleted | Remove the legacy queue implementation. |
| `api/main.py` | Deleted | Retire the separate HTTP service. |
| `api/prediction.py` | Deleted | Remove the legacy prediction service. |
| `api/schemas.py` | Deleted | Remove legacy HTTP schemas. |
| `api/.gitkeep` | Deleted | Remove the obsolete API placeholder. |
| `dashboard/.gitkeep` | Deleted | Remove the replaced dashboard placeholder. |
| `tests/unit/test_api.py` | Deleted | Remove tests for the retired API. |
| `tests/unit/test_dashboard.py` | Deleted | Remove tests for the retired dashboard. |
| `tests/unit/test_dashboard_queue.py` | Deleted | Remove tests for the retired queue. |
| `docs/API_GUIDE.md` | Deleted | Remove the retired API launch guide. |
| `docs/DASHBOARD_GUIDE.md` | Deleted | Remove the retired dashboard launch guide. |
| `src/dastak/data/prepare_logistics.py` | Deleted | Retire the superseded v2 preparation entrypoint. |
| `artifacts/prepared/logistics_v2/manifest.json` | Deleted | Remove superseded generated v2 snapshot. |
| `artifacts/prepared/logistics_v2/preprocessor.joblib` | Deleted | Remove superseded generated v2 snapshot. |
| `artifacts/prepared/logistics_v2/train_metadata.parquet` | Deleted | Remove superseded generated v2 snapshot. |
| `artifacts/prepared/logistics_v2/validation_metadata.parquet` | Deleted | Remove superseded generated v2 snapshot. |
| `artifacts/prepared/logistics_v2/X_train.parquet` | Deleted | Remove superseded generated v2 snapshot. |
| `artifacts/prepared/logistics_v2/X_validation.parquet` | Deleted | Remove superseded generated v2 snapshot. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`.
- **Verification:** 75 pytest tests passed, Ruff and git diff --check passed. All six saved models and metrics loaded. Streamlit assessment, insights and queue smoke checks passed. Markdown local links resolved.
- **Limitation:** The workspace remains a research preview with unverified seller timing and uncalibrated scores. Removed API and dashboard files were previously untracked; the generated v2 snapshot was ignored by Git.
- **Commit:** Pending commit.
- **Suggested commit:** `chore: consolidate unified workspace and retire legacy interfaces`
- **Next task:** Verify approval-time feature availability and evaluate on independent data.

---

## DAS-048 - Consolidate documentation

- **Status:** Completed.
- **Date:** 2026-12-28.
- **Why now:** Older baseline reports made the current workspace documentation difficult to navigate.
- **Why needed:** Provide one documentation index and preserve research evidence in a single historical reference.
- **Result:** Consolidated ten reports, updated links and retained current contracts and model policies.
- **Feature files changed:** 19.

| File | Action | Reason |
|---|---|---|
| `docs/BASELINE_RESEARCH.md` | Added | Consolidate original baseline and audit reports with section anchors. |
| `docs/DECISION_LOG.md` | Modified | Update references to consolidated research sections. |
| `docs/FEATURE_CONTRACT.md` | Modified | Update references to consolidated research sections. |
| `docs/EDA/fixed_followup/index.html` | Modified | Update report links to consolidated research sections. |
| `docs/EDA/operational_queue/index.html` | Modified | Update report links to consolidated research sections. |
| `src/dastak/analysis/fixed_followup.py` | Modified | Update generated report links. |
| `src/dastak/analysis/operational_coverage.py` | Modified | Update generated report links. |
| `docs/DATA_AUDIT.md` | Deleted | Merged into BASELINE_RESEARCH.md. |
| `docs/GEOGRAPHY_AUDIT.md` | Deleted | Merged into BASELINE_RESEARCH.md. |
| `docs/PREPROCESSING.md` | Deleted | Merged into BASELINE_RESEARCH.md. |
| `docs/BASELINE_TRAINING.md` | Deleted | Merged into BASELINE_RESEARCH.md. |
| `docs/BENCHMARKING.md` | Deleted | Merged into BASELINE_RESEARCH.md. |
| `docs/FOLLOWUP_POLICY.md` | Deleted | Merged into BASELINE_RESEARCH.md. |
| `docs/SENSITIVITY_30D.md` | Deleted | Merged into BASELINE_RESEARCH.md. |
| `docs/OPERATIONAL_EVALUATION.md` | Deleted | Merged into BASELINE_RESEARCH.md. |
| `docs/FULL_QUEUE_BENCHMARK.md` | Deleted | Merged into BASELINE_RESEARCH.md. |
| `docs/CALIBRATION_ANALYSIS.md` | Deleted | Merged into BASELINE_RESEARCH.md. |
| `docs/README.md` | Added | Add a navigation index for current and historical documentation. |
| `README.md` | Modified | Link the documentation index from the project README. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`.
- **Verification:** 75 pytest tests passed, Ruff and git diff --check passed. Local Markdown links resolved and both updated visual report links were checked.
- **Commit:** Pending commit.
- **Suggested commit:** `docs: consolidate baseline research and add documentation index`
- **Next task:** Verify approval-time feature availability and evaluate on independent data.

---

## DAS-049 - Integrate supplied logo

- **Status:** Completed.
- **Date:** 2026-12-28.
- **Why now:** The developer approved the dashboard branding.
- **Why needed:** Give the workspace a recognizable header and browser icon.
- **Result:** Display the cropped wordmark and use a square mark for the tab. The supplied logo.png is unchanged.
- **Feature files changed:** 5.

| File | Action | Reason |
|---|---|---|
| `dashboard/logistics_app.py` | Modified | Render the header logo and tab icon. |
| `dashboard/branding.py` | Added | Crop transparent margins and prepare the icon. |
| `tests/unit/test_branding.py` | Added | Test image preparation and header rendering. |
| `requirements.txt` | Modified | Declare the already installed Pillow dependency used for image preparation. |
| `docs/LOGISTICS_DASHBOARD.md` | Modified | Document the branding behavior. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`.
- **Verification:** Streamlit rendered an image element without exceptions. Full pytest passed 80 tests and Ruff passed.
- **Alternative:** A separate pre-cropped asset could be maintained. Runtime cropping keeps the supplied image as the single source.
- **Limitation:** The tab mark crop assumes the supplied wordmark layout.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: integrate Dastak branding in workspace`
- **Next task:** Verify feature availability and independent evaluation readiness.

---

## DAS-050 - Audit availability and prepare independent evaluation

- **Status:** Blocked for independent execution. Source audit and evaluator completed.
- **Date:** 2026-12-28.
- **Why now:** The geography candidate was selected using reused validation data.
- **Why needed:** Verify approval-time evidence and avoid claiming independent performance from exposed data.
- **Result:** Read-only PostgreSQL and CSV checks matched the source hashes and found no approvals after September 2018. Documented feature availability and added a fixed-model evaluator for separately supplied data. Seller assignment and promise revisions remain unverified.
- **Feature files changed:** 7.

| File | Action | Reason |
|---|---|---|
| `src/dastak/evaluate_independent.py` | Added | Validate provenance, dates, overlap and artifact integrity before scoring fixed models. |
| `tests/unit/test_independent_evaluation.py` | Added | Test provenance, leakage guards and unknown-label handling. |
| `docs/INDEPENDENT_EVALUATION.md` | Added | Record source evidence, limitations and evaluation instructions. |
| `docs/README.md` | Modified | Link the audit from the documentation index. |
| `docs/FEATURE_CONTRACT.md` | Modified | Link the availability evidence. |
| `docs/ROADMAP.md` | Modified | Separate completed audit work from independent evaluation. |
| `docs/DECISION_LOG.md` | Modified | Record the independent-evidence decision. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`.
- **Verification:** 80 pytest tests passed, Ruff and git diff --check passed. A synthetic end-to-end evaluation loaded the fixed models successfully. No independent performance result was produced.
- **Limitation:** Provenance attestations and automated overlap checks cannot establish true independence or historical feature availability.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: audit feature availability and guard independent evaluation`
- **Next task:** Obtain an untouched cohort with timestamped seller and promise records, then evaluate without tuning on it.

---

## DAS-051 - Remove previous model charts

- **Status:** Completed.
- **Date:** 2026-12-28.
- **Why now:** The final report will be created after model work is complete.
- **Why needed:** Prevent historical model charts from being reused in the final report.
- **Result:** Removed three stored baseline model charts and their embeds. Preserved numeric results, dataset-only EDA figures and the supplied logo.
- **Feature files changed:** 9.

| File | Action | Reason |
|---|---|---|
| `docs/experiments/calibration_026/calibration.png` | Deleted | Remove the historical calibration chart. |
| `docs/experiments/full_queue_025/comparison.png` | Deleted | Remove the historical model comparison chart. |
| `docs/experiments/holdout_028/holdout.png` | Deleted | Remove the historical holdout chart. |
| `docs/experiments/calibration_026/index.html` | Modified | Remove the missing chart embed. |
| `docs/experiments/full_queue_025/index.html` | Modified | Remove the missing chart embed. |
| `docs/experiments/holdout_028/index.html` | Modified | Remove the missing chart embed. |
| `docs/BASELINE_RESEARCH.md` | Modified | Describe the remaining tabular reports. |
| `docs/MODEL_CARD.md` | Modified | Update the holdout report description. |
| `docs/ML_PIPELINE_GUIDE.md` | Modified | Update the holdout report description. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`.
- **Verification:** 80 pytest tests passed, Ruff and git diff --check passed. The three reports contain no image embeds. The frozen model loaded with integrity checks.
- **Limitation:** Historical reproduction scripts can still generate their original charts when explicitly rerun. They remain unchanged to preserve reproducibility and frozen source hashes.
- **Commit:** Pending commit.
- **Suggested commit:** `docs: remove historical model chart assets`
- **Next task:** Obtain independent data and finish model evaluation before creating the final report.

---

## DAS-052 - Consolidate dashboard entrypoint

- **Status:** Completed.
- **Date:** 2026-12-28.
- **Why now:** The developer requested a single app.py entrypoint.
- **Why needed:** Simplify the launch command while retaining modular helpers.
- **Result:** Renamed the unified Streamlit entrypoint to dashboard/app.py and updated its references.
- **Feature files changed:** 5.

| File | Action | Reason |
|---|---|---|
| `dashboard/logistics_app.py` -> `dashboard/app.py` | Renamed | Use the permanent dashboard entrypoint. |
| `tests/unit/test_branding.py` | Modified | Test the renamed app. |
| `README.md` | Modified | Update the launch command. |
| `docs/ARCHITECTURE.md` | Modified | Update the component path. |
| `docs/LOGISTICS_DASHBOARD.md` | Modified | Update dashboard launch instructions. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`.
- **Verification:** 80 pytest tests passed, Ruff and git diff --check passed, and the frozen model integrity check passed.
- **Limitation:** The original entrypoint was untracked in the working tree, so Git may display the renamed file as a new file.
- **Commit:** Pending commit.
- **Suggested commit:** `refactor: rename unified dashboard entrypoint to app.py`
- **Next task:** Obtain independent data for model evaluation.

---

## DAS-053 - Selective dashboard redesign

- **Status:** Completed.
- **Date:** 2026-12-28.
- **Why now:** The developer approved selected improvements from the supplied redesign.
- **Why needed:** Simplify navigation and session controls while retaining the current scoring workflow.
- **Result:** Added compact workspace navigation, single/CSV modes, reset confirmation, a result card and model comparison bars. Retained class display, adjustable pagination and visible model limitations.
- **Feature files changed:** 4.

| File | Action | Reason |
|---|---|---|
| `dashboard/app.py` | Modified | Improve navigation, assessment, results, insights and reset controls. |
| `dashboard/theme.py` | Modified | Add lightweight card styling and a borderless shaded cursor without backdrop blur. |
| `tests/unit/test_dashboard_navigation.py` | Added | Test navigation, queue pagination and reset. |
| `docs/LOGISTICS_DASHBOARD.md` | Modified | Describe the updated controls and session reset. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`.
- **Verification:** 81 pytest tests passed. Ruff and git diff --check passed. Streamlit checks covered navigation, a 12-order queue, reset, and insights for all six models. Port 8511 returned HTTP 200.
- **Alternative:** The complete supplied theme used backdrop blur and fixed pagination. The selective design retains lightweight rendering and adjustable page size.
- **Limitation:** Automated checks cover behavior and rendering elements. Visual appearance can vary by browser and screen size.
- **Commit:** Pending commit.
- **Suggested commit:** `feat: refine dashboard navigation and review workspace`
- **Next task:** Obtain independent data for the pending model evaluation.

---

## DAS-054 - Implement responsive workspace design

- **Status** Completed on 2026-12-28.
- **Why now** The supplied designs cover assessment, queue and insights.
- **Why needed** Provide navigation and scoring controls on desktop and mobile.
- **Result** Sidebar, bottom navigation, percentage scores and live metrics. Mobile uses one responsive form.
- **Feature files changed** 5.

| File | Action | Reason |
|---|---|---|
| dashboard/app.py | Modified | Connect navigation, score display and queue actions to session data. |
| dashboard/theme.py | Modified | Apply the supplied palette, typography and responsive layouts. |
| tests/unit/test_dashboard_navigation.py | Modified | Check mobile buttons, theme, review status and risk formatting. |
| docs/LOGISTICS_DASHBOARD.md | Modified | Explain controls and score scale. |
| README.md | Modified | Match the active port 8511. |

- **Tracking update** docs/DEVELOPMENT_LOG.md.
- **Verification** 81 tests passed, Ruff and git diff --check passed. Verified six model counts and the narrow browser menu after a CSS fix.
- **Commit** Pending commit.
- **Suggested commit** `feat: implement responsive Dastak workspace design`
- **Next task** Obtain fresh orders for independent evaluation.

---

## DAS-055 - Fit desktop workspace and move feedback to popups

- **Status** Completed on 2026-12-28.
- **Why now** Inline notices and stacked controls pushed the assessment and queue below the viewport.
- **Why needed** Keep results and actions visible during review.
- **Result** Persistent logo, animated theme switch, popup feedback and fixed desktop workspace.
- **Feature files changed** 4.

| File | Action | Reason |
|---|---|---|
| dashboard/app.py | Modified | Move branding and theme controls, show feedback in popups and compact the queue. |
| dashboard/theme.py | Modified | Style the glass switch and constrain desktop scrolling to the table. |
| tests/unit/test_dashboard_navigation.py | Modified | Check success and error popups. |
| docs/LOGISTICS_DASHBOARD.md | Modified | Explain the header and viewport behavior. |

- **Tracking update** docs/DEVELOPMENT_LOG.md.
- **Verification** 81 tests passed, Ruff and git diff --check passed. Browser checks at 1536 × 686 confirmed the assessment and one-order queue fit and the logo remained visible in both sidebar states.
- **Limitation** Smaller windows allow page scrolling.
- **Commit** Pending commit.
- **Suggested commit** `fix: fit dashboard views and show submission feedback in popups`
- **Next task** Obtain independent order data for evaluation.

---

## DAS-056 - Refine sidebar, queue and item entry

- **Status** Completed on 2026-12-28.
- **Why now** The grid showed hover scrollbars and the item editor crowded required fields.
- **Why needed** Improve legibility and preserve queue position when filtering leaves the same orders.
- **Result** Glass sidebar with logo toggle, stable budget filtering, wide comparison dialog and labeled item fields.
- **Feature files changed** 5.

| File | Action | Reason |
|---|---|---|
| dashboard/app.py | Modified | Render escaped queue rows, isolate queue updates, add item navigation and expand metrics. |
| dashboard/theme.py | Modified | Style sidebar, toggle, logo and tables. |
| tests/unit/test_branding.py | Modified | Check the embedded sidebar wordmark. |
| tests/unit/test_dashboard_navigation.py | Modified | Verify item navigation, filtering, review status and pagination. |
| docs/LOGISTICS_DASHBOARD.md | Modified | Explain the logo control and product entry. |

- **Tracking update** docs/DEVELOPMENT_LOG.md.
- **Verification** 81 tests passed before final icon and spacing adjustments. Ruff and git diff --check passed. Browser checks confirmed logo hover and collapse, four retained orders, the 1000 px comparison and required fields.
- **Limitation** Long queues use internal scrolling with hidden scrollbars.
- **Commit** Pending commit.
- **Suggested commit** `feat: refine dashboard navigation, queue and item entry`
- **Next task** Obtain independent order data for model evaluation.

---

## DAS-057 - Restore sidebar and animate logo control

- **Status** Completed on 2026-12-28.
- **Why now** The developer requested the previous sidebar appearance.
- **Why needed** Restore the flat layout and make the toggle transition smoother.
- **Result** Full-height sidebar with animated logo, arrow and header spacing.
- **Feature files changed** 1.

| File | Action | Reason |
|---|---|---|
| dashboard/theme.py | Modified | Restore the original sidebar spacing and colors and animate hover, keyboard focus and press states. |

- **Tracking update** docs/DEVELOPMENT_LOG.md.
- **Verification** Three branding and navigation tests passed. Ruff and git diff --check passed. Browser checks covered collapse, hover and expansion.
- **Commit** Pending commit.
- **Suggested commit** `fix: restore sidebar styling and animate the logo toggle`
- **Next task** Obtain independent order data for model evaluation.

---

## DAS-058 - Compact metrics comparison

- **Status** Completed on 2026-12-28.
- **Why now** The comparison dialog had excess blank space.
- **Why needed** Keep six models easy to compare.
- **Result** Reduced dialog width and row padding and aligned numeric columns.
- **Feature files changed** 1.
- **Modified** `dashboard/theme.py` for responsive comparison spacing.
- **Tracking update** `docs/DEVELOPMENT_LOG.md`.
- **Verification** Browser measured 760 × 449 px versus 1000 × 528 px. Three targeted tests, Ruff and git diff --check passed.
- **Commit** Pending commit.
- **Suggested commit** `fix: compact the model comparison dialog`
- **Next task** Obtain independent order data for evaluation.

---

## DAS-059 - Restore dark mode contrast

- **Status** Completed on 2026-12-28.
- **Why now** Light buttons and dark placeholders made text difficult to see.
- **Why needed** Keep navigation, order entry and review readable.
- **Result** Applied dark theme colors to controls, headings, result text and overlays.
- **Feature files changed** 1.
- **Modified** `dashboard/theme.py` to pair foreground and background colors in dark mode.
- **Tracking update** `docs/DEVELOPMENT_LOG.md`.
- **Verification** Browser checked both themes, assessment, queue, insights and comparison. Three targeted tests, Ruff and git diff --check passed.
- **Commit** Pending commit.
- **Suggested commit** `fix: restore dashboard text contrast in dark mode`
- **Next task** Obtain independent order data for evaluation.

---

## DAS-060 — Compact comparison and restore theme toggle

- **Status:** Completed on 2026-12-28.
- **Why now:** The comparison dialog showed substantial unused width, and the theme control was reported unreliable with the sidebar closed.
- **Why needed:** Keep the modal fitted to its content and make theme state changes independent of sidebar layout.
- **Result:** Use Streamlit's small dialog width, remove the ineffective table-dependent width rule, and give the theme button a state-reading callback and explicit interaction layer.
- **Feature files changed:** 3.

| File (exact repository path) | Action | Reason (short) |
|---|---|---|
| `dashboard/app.py` | Modified | Constrain comparison dialog width and toggle current theme state directly. |
| `dashboard/theme.py` | Modified | Remove the table-dependent width selector and keep the theme control above layout layers. |
| `tests/unit/test_dashboard_navigation.py` | Modified | Verify both theme states and render the comparison dialog through AppTest. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`.
- **Verification:** 82 pytest tests passed with a private temporary directory; Ruff and `git diff --check` passed. AppTest exercised both theme transitions and comparison-dialog rendering. Visual browser validation was unavailable because the Playwright Chromium executable is not installed.
- **Limitation:** The closed-sidebar click path was not independently verified in a real browser; the callback and control layering are covered indirectly.
- **Commit:** Pending commit.
- **Suggested commit:** `fix: compact model comparison and stabilize theme toggle`
- **Next task:** DAS-061 — address full-model extrapolation for extreme item counts and missing product measurements, then re-evaluate without hard-coded risk scores.

---

## DAS-061 — Stabilize extreme-count logistic scoring

- **Status:** Completed on 2026-12-28.
- **Why now:** The 52-unit example was far outside training counts, and rare missing-measurement flags were standardized to extreme values.
- **Why needed:** Keep out-of-range counts and binary flags from dominating the full logistic score through accidental extrapolation.
- **Result:** Added train-fitted item-count clipping and scaled only continuous values. Kept the original model and added the new logistic candidate as an experimental dashboard option.
- **Feature files changed:** 10.

| File (exact repository path) | Action | Reason (short) |
|---|---|---|
| `src/dastak/features/training_pipeline.py` | Modified | Cap item counts and keep clipping/missingness indicators binary. |
| `src/dastak/diagnose_logistics.py` | Modified | Adapt the scaler when ablation pipelines select numeric subsets. |
| `dashboard/unified_models.py` | Modified | Load and report the separately trained robust logistic candidate. |
| `tests/unit/test_training_pipeline.py` | Modified | Verify extreme counts are capped and binary flags remain unscaled. |
| `tests/unit/test_logistics_diagnostics.py` | Modified | Exercise subset ablation fitting with the revised scaler. |
| `tests/unit/test_logistics_features.py` | Modified | Assert item-count scaling from its new capped feature group. |
| `docs/TRAINING_PIPELINE.md` | Modified | Document train-fitted count caps and unscaled indicators. |
| `docs/LOGISTICS_DASHBOARD.md` | Modified | Describe the experimental candidate and its limitations. |
| `docs/LOGISTICS_BENCHMARK.md` | Modified | Record example score, validation comparison and reproducibility paths. |
| `docs/DECISION_LOG.md` | Modified | Record why the new candidate remains separate from the original. |

- **Generated local artifacts:** `artifacts/prepared/logistics_das061`, `artifacts/experiments/logistics_das061`, and `artifacts/experiments/logistics_das061_diagnostics` (Git-ignored; prior artifacts preserved).
- **Verification:** 84 pytest tests passed; Ruff and `git diff --check` passed. Reprepared 60,442 training and 13,844 validation rows, trained all candidates and regenerated ablations. The reconstructed 52-unit input changed from 0.000477% to 33.2716% on the robust candidate. On the reused validation set, it selected 84 known late orders versus 87 for the original logistic model; average precision was 0.08872 versus 0.08940.
- **Limitation:** The new candidate remains uncalibrated and validation was previously reused. No dimensions or weight were entered for the example; this model cannot infer that items are physically large. Independent evaluation remains blocked.
- **Commit:** Pending commit.
- **Suggested commit:** `fix: stabilize logistic scoring for extreme order inputs`
- **Next task:** Independent evaluation — wait for a fresh cohort with point-in-time feature evidence before making performance claims.

---

## DAS-062 — Align geography preview and evaluator

- **Status** Completed on 2026-12-29.
- **Why now** The older preparation hashes differ from current feature code.
- **Why needed** Keep the model, training prior and dashboard metrics tied to one experiment.
- **Result** Both paths now use DAS-061. The shared loader verifies hashes before loading.
- **Feature files changed** 6.

| File | Action | Reason |
|---|---|---|
| src/dastak/models/geography.py | Added | Centralize artifact paths and integrity checks. |
| dashboard/unified_models.py | Modified | Load the verified preview and linked validation metrics. |
| src/dastak/evaluate_independent.py | Modified | Use the matching training prior and record model and preparation hashes. |
| tests/unit/test_independent_evaluation.py | Modified | Reject altered sources, model files and mismatched results. |
| docs/LOGISTICS_DASHBOARD.md | Modified | Document artifact paths and measured validation results. |
| docs/INDEPENDENT_EVALUATION.md | Modified | Explain the fixed candidate and report provenance. |

- **Tracking update** docs/DEVELOPMENT_LOG.md.
- **Verification** 85 tests passed. Ruff and git diff --check passed. The evaluator scored three synthetic orders with one unknown outcome across all three comparisons. AppTest displayed 93 known late selections from the reused validation period.
- **Limitation** Independent performance remains unmeasured pending fresh data.
- **Commit** Pending commit.
- **Suggested commit** `fix: align geography preview and independent evaluation with DAS-061`
- **Next task** Prepare a visual report and demo using documented validation evidence.

---

## DAS-063 — Prepare placement report and demo

- **Status** Completed on 2026-12-29.
- **Why now** The dashboard and evaluator share the verified DAS-061 candidate.
- **Why needed** Demonstrate daily ranking and explain validation results.
- **Result** Five presentation pages, a feature chart, a walkthrough and a synthetic batch.
- **Feature files changed** 6.

| File | Action | Reason |
|---|---|---|
| docs/REPORT/Dastak.pdf | Added | Present the workflow, results and limitations. |
| docs/REPORT/feature_comparison.png | Added | Show DAS-061 feature comparisons for slides. |
| docs/REPORT/demo_orders.csv | Added | Exercise the daily budget with 24 synthetic orders. |
| docs/REPORT/README.md | Added | Document the demo, metrics and interview practice. |
| docs/README.md | Modified | Link the report. |
| docs/ROADMAP.md | Modified | Record the reproducible demo. |

- **Tracking update** docs/DEVELOPMENT_LOG.md.
- **Verification** Checked five PDF pages, chart rendering and local report links. The actual CSV parser, ZIP lookup, saved model and ranker processed 24 orders with 20 selected and four outside the budget. All 24 scored below 0.5. Git diff --check passed. Documentation and fixture only.
- **Limitation** Validation was reused. Independent evaluation requires new orders and approval-time records.
- **Commit** Pending commit. The preceding demo milestone was published as 0d82c9d.
- **Suggested commit** `docs: add Dastak placement report and synthetic demo`
- **Next task** Evaluate a fresh cohort once source evidence is available.

---

## DAS-064 — Package the local demo with Docker

- **Status** Completed on 2026-12-29.
- **Why now** The local demo needs a reproducible runtime.
- **Why needed** Match the frozen model environment on Linux.
- **Result** Built dastak:dev and launched the dashboard image dastak:demo on localhost port 8512.
- **Feature files changed** 6 including developer additions.

| File | Action | Reason |
|---|---|---|
| Dockerfile | Added by developer and modified | Build the app with pinned dependencies and run Streamlit as a non-root user. |
| requirements-docker.txt | Added by developer | Pin runtime packages. |
| .dockerignore | Added by developer | Exclude credentials, local data, models and caches. |
| compose.yaml | Added | Mount 14 required files read-only and check server health. |
| README.md | Modified | Add the Docker launch command. |
| docs/LOGISTICS_DASHBOARD.md | Modified | Explain prerequisites, smoke checks and lifecycle commands. |

- **Tracking update** docs/DEVELOPMENT_LOG.md.
- **Verification** Docker build passed. A temporary container imported psycopg and printed Python 3.13.9, Streamlit 1.69.0, scikit-learn 1.10.0, pandas 3.1.2 and joblib 1.6.0.
- **Container verification** Compose config passed. The dashboard was healthy and the host endpoint returned ok. All 14 mounts were read-only. Seven models scored 24 synthetic orders. Geography ranked DEMO-19 first and selected 20 of 24. AppTest verified queue rendering and 93 known late selections in insights. Full pytest passed 85 tests. Ruff and git diff --check passed.
- **Limitation** The local files must be supplied separately. The health endpoint checks server availability.
- **Commit** Pending commit.
- **Suggested commit** `feat: package Dastak dashboard with Docker Compose`
- **Next task** DAS-065 — Review hosting options and dataset terms before public deployment.

---

## DAS-065 — Prepare Render deployment

- **Status** In progress on 2026-12-29. Local image verified. Public GitHub deployment approved. Render activation pending.
- **Why now** The local Compose mounts are unavailable on Render.
- **Why needed** Supply the trusted assets within the free service memory limit.
- **Result** Built dastak:render with 13 artifact files and 19,015 ZIP medians. The ignored bundle is under artifacts/render-hnuu4nb0.
- **Feature files changed** 27.

| File | Action | Reason |
|---|---|---|
| Dockerfile.render | Added | Package the curated assets and read Render's PORT. |
| scripts/prepare_render.py | Added | Verify models, prepare the compact lookup and check coordinate equality. |
| dashboard/app.py | Modified | Read the optional packaged lookup and display Olist attribution. |
| docs/RENDER.md | Added | Document build, hosting, verification and data terms. |
| docs/README.md | Modified | Link the deployment guide. |
| .gitignore | Modified | Allow public model files under deploy. |
| .gitattributes | Added | Normalize text and preserve binary artifacts. |
| render.yaml | Added | Define the free web service and health check. |
| docs/DECISION_LOG.md | Modified | Record the public deployment decision. |
| README.md | Modified | Link the public demo setup. |
| docs/ROADMAP.md | Modified | Track hosting progress. |
| docs/REPORT/README.md | Modified | Explain the deployment assets. |
| deploy/artifacts/experiments/logistics_das041/hist_gradient_boosting.joblib | Added | Provide the fitted scoring pipeline. |
| deploy/artifacts/experiments/logistics_das041/logistic.joblib | Added | Provide the fitted scoring pipeline. |
| deploy/artifacts/experiments/logistics_das041/metrics.json | Added | Supply model metadata and evaluation evidence. |
| deploy/artifacts/experiments/logistics_das041/mlp.joblib | Added | Provide the fitted scoring pipeline. |
| deploy/artifacts/experiments/logistics_das041/random_forest.joblib | Added | Provide the fitted scoring pipeline. |
| deploy/artifacts/experiments/logistics_das061/logistic.joblib | Added | Provide the fitted scoring pipeline. |
| deploy/artifacts/experiments/logistics_das061/metrics.json | Added | Supply model metadata and evaluation evidence. |
| deploy/artifacts/experiments/logistics_das061_diagnostics/diagnostics.json | Added | Supply model metadata and evaluation evidence. |
| deploy/artifacts/experiments/logistics_das061_diagnostics/preview_manifest.json | Added | Supply model metadata and evaluation evidence. |
| deploy/artifacts/experiments/logistics_das061_diagnostics/time_geo_preview.joblib | Added | Provide the fitted scoring pipeline. |
| deploy/artifacts/models/dastak_logistic_v1/manifest.json | Added | Supply model metadata and evaluation evidence. |
| deploy/artifacts/models/dastak_logistic_v1/pipeline.joblib | Added | Provide the fitted scoring pipeline. |
| deploy/artifacts/prepared/logistics_das061/manifest.json | Added | Supply model metadata and evaluation evidence. |
| deploy/README.md | Added | Credit the dataset and document terms. |
| deploy/zip_medians.csv | Added | Supply 19,015 ZIP medians. |

- **Tracking update** docs/DEVELOPMENT_LOG.md.
- **Verification** 85 tests passed. Ruff and git diff --check passed. The local image returned ok on port 8513 with PORT=10000. AppTest scored 24 synthetic orders across seven models under a 512 MiB limit. Peak process RSS was 268 MiB. The queue and insights rendered successfully. A clean staged Git export also built and passed all seven scoring checks with 24 orders under 512 MiB.
- **Limitation** Single-session verification only. The initial release required the DAS-066 integrity fix.
- **Commit** c0df56e.
- **Suggested commit** `feat: publish self-contained Dastak demo for Render`
- **Next step** DAS-066 — Verify the live demo and resolve the manifest mismatch.

---

## DAS-066 — Restore live model verification

- **Status** Completed on 2026-12-29. Live retest passed.
- **Why now** Render served c0df56e and returned ok for health, but scoring and insights failed.
- **Why needed** Git normalized the prepared manifest to LF, changing its SHA-256. All four source hashes matched.
- **Result** Restored the exact manifest bytes. The earlier Windows checkout test missed the Git blob mismatch.
- **Feature files changed** 2.

| File | Action | Reason |
|---|---|---|
| .gitattributes | Modified | Preserve the verified manifest bytes during checkout. |
| deploy/artifacts/prepared/logistics_das061/manifest.json | Modified | Restore original CRLF bytes to match the preview hash. |

- **Tracking update** docs/DEVELOPMENT_LOG.md.
- **Verification** Git archive hash matched. Docker build and AppTest passed with 24 synthetic orders, seven models, queue and insights under 512 MiB.
- **Commit** 25e3bd8.
- **Suggested commit** fix: preserve exact training manifest bytes for Render
- **Live verification** https://dastak-order-review.onrender.com returned ok for health. The Streamlit session scored DEMO-01 at 29.0% and displayed rank 1 of 1, pending review, and 1/1 mapped in the queue. Insights returned 93 known late orders selected and 33.45% conditional recall. The browser stalled during navigation, so the retest used the Streamlit protocol.
- **Next task** Rehearse the placement demo using synthetic orders and explain score versus rank.

## DAS-067 — Stabilize model insights and theme switching

- **Status** Completed locally on 2026-12-29.
- **Why now** The comparison and theme controls felt unstable during the demo.
- **Why needed** Keep metric values visible while toggling themes.
- **Result** Reused metrics until artifact modification times change, stabilized the theme button, and widened the responsive comparison dialog.
- **Feature files changed** 3.

| File | Action | Reason |
|---|---|---|
| dashboard/app.py | Modified | Cache verified comparisons, keep a fixed toggle label and widen the dialog. |
| dashboard/theme.py | Modified | Cache styles, smooth the switch and improve table fit and contrast. |
| tests/unit/test_dashboard_navigation.py | Modified | Check metric stability and all model rows across theme changes. |

- **Tracking update** docs/DEVELOPMENT_LOG.md, including the pre-existing DAS-065 and DAS-066 live verification edits.
- **Verification** 85 pytest tests passed. Ruff passed. Local browser on port 8515 showed all seven rows with a 680 by 446 px dialog and no overflow in both themes. The initial local server failed to respond and the second lacked PYTHONPATH. The working launch used src and the repository root.
- **Limitation** Browser verification covered one desktop viewport. Render still runs the previous version.
- **Commit** d6b32fe.
- **Suggested commit** fix: stabilize theme switching and model comparisons
- **Next task** Publish the tested UI and check the Render demo.

## DAS-068 — Finalize the portfolio demo

- **Status** Completed locally on 2026-12-29.
- **Why now** The hosted service and earlier documentation had diverged.
- **Why needed** Make the demo reproducible and understandable for reviewers.
- **Result** Updated the portfolio documentation, help, sample workflow and queue. Prepared a LinkedIn draft and three browser screenshots.
- **Feature files changed** 21. Includes three files with earlier DAS-067 changes.

| File | Action | Reason |
|---|---|---|
| README.md | Modified | Lead with the live demo, results and fresh-clone instructions. |
| dashboard/app.py | Modified | Add the guide and sample workflow, simplify the form and make queue columns selectable. |
| dashboard/theme.py | Modified | Style the guide and improve desktop table and form fit. |
| Dockerfile | Modified | Include the synthetic CSV in the development container. |
| Dockerfile.render | Modified | Include the sample in the hosted build. |
| deploy/README.md | Modified | Connect the public assets to the hosted workspace. |
| docs/ARCHITECTURE.md | Modified | Separate training inputs from inference assets. |
| docs/DECISION_LOG.md | Modified | Record the sample and queue design tradeoffs. |
| docs/FROZEN_MODEL_POLICY.md | Modified | Distinguish local training outputs from the curated copy. |
| docs/LOGISTICS_BENCHMARK.md | Modified | Link the subsequent ablations and current results. |
| docs/LOGISTICS_DASHBOARD.md | Modified | Document the help icon, sample and compact queue. |
| docs/LOGISTICS_DIAGNOSTICS.md | Modified | Label the historical 90-selection run. |
| docs/MODEL_CARD.md | Modified | Identify the published time-only comparison. |
| docs/README.md | Modified | Link the live demo and current research report. |
| docs/RENDER.md | Modified | Record hosting verification and exact-byte requirements. |
| docs/REPORT/README.md | Modified | Explain the sample walkthrough and hosted option. |
| docs/ROADMAP.md | Modified | Mark deployment verified and separate future research. |
| docs/SPLIT_POLICY.md | Modified | Clarify the historical split policy. |
| docs/TRAINING_PIPELINE.md | Modified | Connect preprocessing to the later classifiers. |
| scripts/prepare_render.py | Modified | Correct the bundle description. |
| tests/unit/test_dashboard_navigation.py | Modified | Test sample scoring and optional columns. |

- **Tracking update** docs/DEVELOPMENT_LOG.md.
- **Local cleanup** Moved ignored artifacts/das066/, artifacts/das066.zip, artifacts/render-git-check/ and artifacts/render-hnuu4nb0/ to a local build archive outside the repository. These were temporary deployment copies. No tracked files were deleted.
- **External deliverables** Created LinkedIn-post.txt, 01-Assessment.jpg, 02-Review-queue.jpg, 03-Model-insights.jpg and Dastak-LinkedIn.zip outside Git for the launch draft.
- **Verification** Checked local references in 32 Markdown and HTML documents. No broken local file links. The preview manifest matched its expected hash. Ruff passed. One full run failed the sample test during a slow session. The focused rerun passed and the final full run passed all 86 tests. The Render Dockerfile built successfully and scored the 24 bundled orders with seven pipelines under 512 MiB. The 1280 × 720 browser check confirmed hover, keyboard activation, the queue and model insights. The ZIP passed its integrity check.
- **Limitations** The final UI is local. The hosted build still uses the previous release. The desktop check did not cover touch devices.
- **Commit** d6b32fe.
- **Suggested commit** feat: finalize Dastak portfolio demo and documentation
- **Next task** Publish the verified changes and confirm the live sample workflow.

## DAS-069 — Publish and verify portfolio release

- **Status** Completed on 2026-12-29.
- **Why now** The local portfolio build passed the release checks.
- **Why needed** Make the sample workflow available from the public README.
- **Feature files changed** 0. This release publishes the reviewed DAS-067 and DAS-068 changes.
- **Tracking update** docs/DEVELOPMENT_LOG.md.
- **Verification** Local tests, lint and the 512 MiB Docker smoke test passed. Render health returned ok. The first WebSocket handshake timed out. A fresh Streamlit session returned the help panel, scored all 24 built-in orders and ranked DEMO-19 first at 38.1%. Insights reported 93 known late selections, 33.45% conditional recall, 0.0927 average precision and 0.02495 Brier score. The comparison contained seven models.
- **Commit** d6b32fe.
- **Next task** Rehearse the public demo and review the LinkedIn draft before sharing it.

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
