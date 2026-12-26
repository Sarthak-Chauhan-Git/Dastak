# OrderGuard
**Delivery risk prediction and prioritization for e-commerce operations**

Status: planning / starter scaffold. No model, results or deployed service yet.

## Problem
At order approval time, estimate the probability that an order will arrive after its promised delivery date. Rank active orders for manual review under a limited intervention budget. This portfolio project is a simulated decision-support system, not a production logistics service.

## First milestone (start here)
1. Download [Olist Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) individually; check its terms. Place raw CSVs into `data/raw/` locally; do not commit them.
2. Inspect the orders and order-items tables. Write the ER diagram and document assumed table keys.
3. Translate the synthetic fixture in `tests/fixtures/` into SQL inserts or import it. Create an order-level rollup in PostgreSQL; aggregate one-to-many tables before joining.
4. Define the target and check against `expected_order_rollup.csv`. Unknown delivery outcome is not a negative label.
5. Validate uniqueness, missing values, joins and timestamp availability. Document a chronological validation policy before model training.

See [roadmap](docs/ROADMAP.md), [feature contract](docs/FEATURE_CONTRACT.md), [architecture](docs/ARCHITECTURE.md), and [decision log](docs/DECISION_LOG.md).

## Local setup (Windows PowerShell)
Use Python 3.11 or 3.12 in a fresh environment, not your existing GPU environment.
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```
Install PostgreSQL locally and fill your own environment values from `.env.example` when you add the database loader. Never commit real credentials. The starter intentionally does not implement any ML or database code; run commands and dependency locking will evolve with your implementation.

## Reproducibility goals
- Document setup, data provenance, feature definitions and dataset version.
- Keep notebooks exploratory; move reusable code into src/orderguard.
- Build the smallest working end-to-end path before adding extra frameworks.
- Report measured metrics, split dates, support counts and limitations; never invent results.
