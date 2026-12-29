# Dastak (10à¤¤à¤•)

**Which orders should a logistics team review first if it can check only 20 per day?**

Dastak estimates late-delivery risk at payment approval and ranks orders within each approval day. This portfolio project combines PostgreSQL, scikit-learn, Streamlit and Docker.

[Live demo](https://dastak-order-review.onrender.com) · [Walkthrough and results](docs/REPORT/README.md) · [Presentation](docs/REPORT/Dastak.pdf) · [Synthetic orders](docs/REPORT/demo_orders.csv)

## Try the demo

1. Open **Order assessment → CSV upload**. Upload the synthetic CSV or choose **Try 24 sample orders** in the updated workspace. A free Render instance can take a moment to wake up.
2. Open **Review queue**. The default time + geography preview ranks DEMO-19 first at 38.1%. Set the daily capacity to five to see how the review list changes. Use **Session controls → Show all columns** for item and seller details.
3. Open **Model insights** to compare seven saved pipelines. Hover over the **i** in the header for instructions or activate it with a click, tap or keyboard.

The synthetic orders demonstrate the workflow. They have no delivery outcomes. The queue lasts for the current session.

## Validation results

On the April–May 2018 Olist validation period, the time + geography logistic model selected **93 of 278 known late orders** with up to 20 reviews per day. The time-only model selected 40 under the same budget.

| Measure | Result |
|---|---:|
| Conditional recall | 33.45% |
| Conditional precision | 11.92% |
| Known late orders per review slot | 8.02% |
| Average precision | 0.09271 |
| Brier score | 0.02495 |

Of 1,160 review slots, 380 had unknown outcomes. The scores are uncalibrated. The 50% class threshold is diagnostic. Daily rank determines review priority. The validation period was reused for model selection, and seller assignment timing remains unverified. See the [availability audit](docs/INDEPENDENT_EVALUATION.md).

## Run from a fresh clone

With Docker Desktop in Linux container mode, run these commands from the repository root.

~~~powershell
docker build -f Dockerfile.render -t dastak:render .
docker run --rm -p 127.0.0.1:8513:10000 dastak:render
~~~

Open [the local demo](http://127.0.0.1:8513). The image uses the [bundled models and ZIP medians](deploy/README.md). It needs no database, raw CSVs or credentials. See the [Render guide](docs/RENDER.md) for deployment and verification.

## Develop locally

### Docker Compose with local development assets

Start Docker Desktop in Linux container mode. From the repository root run

~~~powershell
docker compose up --build -d --wait
~~~

Open [Dastak on port 8512](http://127.0.0.1:8512). The local model files and
ZIP lookup must be present before launch. See the [Docker guide](docs/LOGISTICS_DASHBOARD.md#docker)
and [demo walkthrough](docs/REPORT/README.md).

### Windows without Docker

Use the existing Python 3.13.9 virtual environment from the repository root.

~~~powershell
$env:PYTHONPATH = 'src;.'
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8511
~~~

Open http://127.0.0.1:8511. The app loads trusted local model artifacts and the local Olist geolocation CSV. See [workspace guide](docs/LOGISTICS_DASHBOARD.md) for the required files and input instructions.

If setting up a new environment, create .venv with Python 3.13.9 and install the project's requirements after reviewing them. Keep credentials in the local .env and raw datasets outside Git. PostgreSQL is used for ingestion and training preparation; the dashboard scores locally.

## How it works

PostgreSQL aggregates item rows into one record per approved order. Chronological splits keep later outcomes out of training. Scikit-learn fits preprocessing on the training cohort. Streamlit scores manual or CSV inputs with the saved pipeline and provides a filterable review queue and CSV export. ZIP distances approximate straight-line distance between median coordinates.

## Develop and verify

~~~powershell
$env:PYTHONPATH = 'src;.'
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
~~~

Browse the [documentation index](docs/README.md). Read the [architecture](docs/ARCHITECTURE.md), [feature contract](docs/FEATURE_CONTRACT.md), [dataset guide](docs/LOGISTICS_DATASET.md), [training pipeline](docs/TRAINING_PIPELINE.md), [benchmark](docs/LOGISTICS_BENCHMARK.md) and [roadmap](docs/ROADMAP.md). Historical experiments and changes are recorded in the [decision log](docs/DECISION_LOG.md) and [development log](docs/DEVELOPMENT_LOG.md).

The code uses [Apache 2.0](LICENSE). The derived ZIP lookup follows the [Olist attribution and data terms](deploy/README.md).
