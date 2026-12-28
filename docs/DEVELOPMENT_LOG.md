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
| DAS-030 | Refresh public project documentation | Completed | 3 | 2026-12-28 |
| DAS-031 | Prepare CI for existing unit tests | Completed | 1 | 2026-12-28 |
| DAS-032 | Align frozen inference environment and scoring checks | Completed (review branch) | 6 | 2026-12-28 |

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

## DAS-030 — Refresh public project documentation

- **Status:** Completed on review branch; not merged.
- **Date:** 2026-12-28
- **Why now:** README still described the starter scaffold after model evaluation.
- **Why needed:** Make project status and evidence accurate for readers.
- **Feature files changed:** 3.

| File | Action | Reason |
|---|---|---|
| `README.md` | Modified | Reflect current pipeline, holdout results and limitations. |
| `docs/ARCHITECTURE.md` | Modified | Separate implemented code from planned services. |
| `docs/banner.svg` | Added | Provide a simple project header. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Compared against model card, frozen policy, metrics CSV and source tree; no model rerun.
- **Commit:** Pending commit.
- **Next task:** Run existing unit tests in CI; no holdout tuning.

## DAS-031 — Prepare CI for existing unit tests

- **Status:** Completed on review branch; CI passed.
- **Date:** 2026-12-28
- **Why now:** The repository has a unit test suite but no runnable CI workflow.
- **Why needed:** Catch regressions without accessing the database or raw data.
- **Feature files changed:** 1.

| File | Action | Reason |
|---|---|---|
| `.github/workflows/unit-tests.yml` | Added | Run existing unit tests in Python 3.13 on pull requests and main. |

- **Verification:** GitHub Actions unit tests completed successfully on commit `cf8a625b518a62ee3e51cd1991d27e857e6b31d3`: https://github.com/Sarthak-Chauhan-Git/Dastak/actions/runs/52287185978. Local environment lacked pytest and psycopg; no local run claimed.
- **Commit:** Pending commit.
- **Next task:** Build the FastAPI prediction endpoint after review.

## DAS-032 — Align frozen inference environment and scoring checks

- **Status:** Completed on review branch; CI passed.
- **Date:** 2026-12-28
- **Why now:** An unpinned installation may be rejected by the frozen artifact loader.
- **Why needed:** Verify an approval-time score in the exact recorded environment before building the API.
- **Feature files changed:** 6.

| File | Action | Reason |
|---|---|---|
| `requirements-inference.txt` | Added | Minimal scoring packages pinned to existing lock. |
| `requirements-test.txt` | Added | Reproducible dataset-free unit-test environment. |
| `README.md` | Modified | Explain pinned installation and comparator limitations. |
| `docs/FROZEN_MODEL_POLICY.md` | Modified | Document how to match the frozen environment. |
| `.github/workflows/unit-tests.yml` | Modified | Test the exact recorded runtime and package versions. |
| `tests/unit/test_frozen_evaluation.py` | Modified | Check one approval-time score and reject environment drift. |

- **Tracking update:** `docs/DEVELOPMENT_LOG.md`
- **Verification:** Confirmed the report and lock agree on pandas, scikit-learn and joblib versions; First CI attempt failed because ubuntu-latest uses Ubuntu 26.04, for which Python 3.13.9 is unavailable. Pinned Ubuntu 24.04 after checking the Actions Python version manifest. [CI run 52302760627](https://github.com/Sarthak-Chauhan-Git/Dastak/actions/runs/52302760627) completed on `4d630e588db7e5145cd32aefabf66d883b66deef`: exact Python and three library versions matched, `pip check` reported no broken requirements, and all 55 unit tests passed. No historical artifact loaded, no holdout queried.
- **Commits:** `eb82218f0ce64006076cf9f50f6996c5b240e480`, `4d630e588db7e5145cd32aefabf66d883b66deef`.
- **Next task:** Implement the FastAPI prediction endpoint after review; return a versioned ranking score, not a calibrated probability.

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
