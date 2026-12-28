# Dastak (10तक)

A placement-oriented ML workspace for estimating late-delivery risk at order approval and prioritizing a limited daily review queue. This is a local research demonstration, not a validated logistics service.

## Run on Windows

Use the existing Python 3.13.9 virtual environment from the repository root.

~~~powershell
$env:PYTHONPATH = 'src;.'
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8511
~~~

Open http://127.0.0.1:8511. The app loads trusted local model artifacts and the local Olist geolocation CSV. See [workspace guide](docs/LOGISTICS_DASHBOARD.md) for the required files and input instructions.

If setting up a new environment, create .venv with Python 3.13.9 and install the project's requirements after reviewing them. Keep credentials in the local .env and raw datasets outside Git. PostgreSQL is used for ingestion and training preparation; the dashboard scores locally.

## Current workflow

Enter an order and its item/seller details or upload the itemized CSV template. Choose a saved model, inspect its score and daily rank, and use the review queue to filter, paginate, mark reviewed and export orders. The time + geography candidate is the default research preview. Other models use different feature sets.

Scores are uncalibrated. Seller timing is unverified, ZIP distances are approximate and the data does not contain actual routes or terrain. The queue is session-only.

## Develop and verify

~~~powershell
$env:PYTHONPATH = 'src;.'
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
~~~

Browse the [documentation index](docs/README.md). Read the [architecture](docs/ARCHITECTURE.md), [feature contract](docs/FEATURE_CONTRACT.md), [dataset guide](docs/LOGISTICS_DATASET.md), [training pipeline](docs/TRAINING_PIPELINE.md), [benchmark](docs/LOGISTICS_BENCHMARK.md) and [roadmap](docs/ROADMAP.md). Historical experiments and changes are recorded in the [decision log](docs/DECISION_LOG.md) and [development log](docs/DEVELOPMENT_LOG.md).

License: Apache 2.0. Check the source dataset's own terms separately.
