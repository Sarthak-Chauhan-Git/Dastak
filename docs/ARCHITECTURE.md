# Current architecture

Dastak is a local research decision-support application. Prediction happens at order approval, using only information assumed available then.

~~~mermaid
flowchart TD
  A[Olist raw CSVs] --> B[PostgreSQL ingestion]
  B --> C[Order-level feature view]
  C --> D[Chronological preparation]
  D --> E[Training and evaluation]
  E --> F[Trusted local model artifacts]
  F --> G[Unified Streamlit workspace]
  H[Manual or CSV order inputs] --> G
  I[Local ZIP coordinates] --> G
  G --> J[Session review queue and export]
~~~

## Components

| Path | Responsibility |
|---|---|
| sql/ | PostgreSQL schemas, order rollups and logistics features |
| src/dastak/data/ | Loading and chronological data preparation |
| src/dastak/features/ | Feature construction and fitted preprocessing |
| src/dastak/models/ and evaluation/ | Frozen baseline and evaluation utilities |
| src/dastak/benchmark_logistics.py | Candidate training and comparison |
| src/dastak/diagnose_logistics.py | Feature ablations and diagnostics |
| dashboard/app.py | Single Streamlit application |
| dashboard/unified_orders.py | Input validation, item aggregation and scoring |
| dashboard/unified_models.py | Trusted local model selection and metrics |
| dashboard/logistics_preview.py | ZIP coordinates, distance and daily ranking |
| dashboard/theme.py | Workspace styling |
| artifacts/ | Local generated models, metrics and training snapshots |
| tests/ | Synthetic unit and SQL quality checks |

The app loads models directly. PostgreSQL is needed to rebuild training data, and the local geolocation CSV is needed by the app. No separate serving process is required. Review decisions remain in the Streamlit session.

The saved time-only v1 model remains a comparison candidate. Its source hashes and artifact must remain intact for integrity verification. The newer models are experimental and have not been independently validated for production.
