# Dastak (10तक)

**Delivery risk prediction for e-commerce operations**

I'm building Dastak to explore a practical question: if an operations team can only review a limited number of orders each day, how can it identify those most likely to arrive late?

This is a portfolio ML engineering project using historical Olist data. It is a simulated decision-support system, not a live logistics service.

![Dastak project banner](docs/banner.svg)

## Where the project stands

- PostgreSQL ingestion, order-level rollups and data quality checks.
- Approval-time feature contract and chronological train/validation splits.
- Baseline and tree-model comparisons, calibration analysis and a frozen logistic regression model.
- A held-out evaluation with a simulated daily review capacity.
- Unit tests, experiment reports and a traceable development log.

The prediction API, dashboard, monitoring and production deployment are still planned.

## Pipeline

```mermaid
flowchart LR
    A[Olist CSVs] --> B[PostgreSQL ingestion]
    B --> C[Order-level features]
    C --> D[Chronological training and validation]
    D --> E[Frozen logistic model]
    E --> F[Held-out daily review queue]
    E -. planned .-> G[FastAPI]
    G -. planned .-> H[Operations dashboard]
```

The prediction cutoff is order approval. Actual delivery times and final order status are not model inputs.

## What the held-out experiment found

The frozen model was evaluated on 18,961 historical approvals, with up to 20 reviews per day (1,725 review slots in total). There were 669 known late outcomes and 352 unknown outcomes.

| Metric | Constant prior | Logistic model |
| --- | ---: | ---: |
| Known late orders selected | 35 | 90 |
| Observed late yield per review slot | 2.03% | 5.22% |
| Recall among known late orders | 5.23% | 13.45% |
| Average precision (known outcomes) | 0.03595 | 0.06202 |

These are historical, documented results. The model still misses most late orders; its scores are intended for ranking rather than calibrated probabilities. Unknown outcomes and the provisional observation cutoff limit interpretation. The experiment cannot establish whether human review actually prevents a delay.

See the [model card](docs/MODEL_CARD.md), [frozen evaluation policy](docs/FROZEN_MODEL_POLICY.md) and [holdout metrics](docs/experiments/holdout_028/metrics.csv).

## Local development

The development environment uses Python 3.13.9 and PostgreSQL. Use a virtual environment and keep credentials in a local ignored `.env`.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest tests/unit
```

Download the [Olist dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) after checking its terms; raw data stays outside Git. See [SQL setup](sql/README.md) and [baseline training](docs/BASELINE_TRAINING.md) for the research workflow.

## Follow the build

- [Roadmap](docs/ROADMAP.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Feature contract](docs/FEATURE_CONTRACT.md)
- [Development log](docs/DEVELOPMENT_LOG.md)
- [Decision log](docs/DECISION_LOG.md)

I'm documenting not just the final model, but the choices behind it: data grain, time-safe features, evaluation and how a model's output translates into an operations decision.

[Apache-2.0 license](LICENSE)
