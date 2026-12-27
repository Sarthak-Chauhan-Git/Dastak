# Four-week build roadmap (target January 2027)
Each phase has a concrete definition of done. This is a target, not a binding personal timetable.

| Week | Build | Exit evidence |
|---|---|---|
| 1 | Data engineering | PostgreSQL schema, tested order-level rollup, dataset audit, EDA, feature contract, chronological split plan |
| 2 | ML | Majority/constant and logistic baselines; one tree model; held-out PR-AUC, precision/recall, calibration, capacity-based recall, explainability |
| 3 | Product | FastAPI /health and /predict endpoints; Streamlit dashboard (risk-ranked orders, explanations, filters); MLflow tracking; reproducible demo |
| 4 | Engineering | Tests and CI; Docker; score/feature drift monitoring with delayed labels; model card, reproduce steps, demo video or hosted demo |

## Work backlog
### Week 1
- [ ] Log exact dataset files, source, licence/terms, schema and version/checksum.
- [ ] Draw ER diagram: orders, items, sellers, customers, products; add payment data only if justified.
- [ ] Load orders and items into PostgreSQL; define keys, timestamps and types.
- [ ] Aggregate items per order; validate no fan-out and correct totals.
- [ ] Define delay outcome (see feature contract); report excluded/unknown rows separately.
- [ ] Audit missingness, class distribution and leakage; add tests.
- [ ] Create chronological split and record observation/label availability windows.

### Week 2
- [x] Establish baseline then compare tree models. See [full-queue benchmark](FULL_QUEUE_BENCHMARK.md).
- [x] Fit preprocessing on training data and use approval-time features. Historical aggregates remain deferred pending availability evidence.
- [x] Record average precision, capacity recall, precision, threshold diagnostics and Brier. See [model card](MODEL_CARD.md).
- [x] Assess calibration on validation and defer fitting a calibrator because of outcome-selection bias.
- [x] Produce coefficient attribution and assess error slices. See [model card](MODEL_CARD.md).
- [x] Freeze the versioned model and evaluate the held-out period under the [frozen policy](FROZEN_MODEL_POLICY.md).

### Week 3
- [ ] Add FastAPI input/output schema, error handling and model version.
- [ ] Build dashboard: risk tiers, sorted queue, explanations, order detail and aggregate metrics.
- [ ] Add MLflow experiment runs and model selection metadata.
- [ ] Simulate a fixed review budget; distinguish assumptions and measured results.

### Week 4
- [ ] Add unit/integration tests and GitHub Actions CI.
- [ ] Containerize the reproducible demo; document local install and deployment.
- [ ] Monitor input/score distributions; measure outcome-based performance only once labels mature.
- [ ] Write model card, screenshots, demo and honest limitations.
- [ ] Record one strong interview example: a data-leakage or join issue and how you fixed it.

## Keep optional until core works
Airflow, Kafka, auto-retraining, Kubernetes, React, multi-cloud and geospatial heatmaps.
