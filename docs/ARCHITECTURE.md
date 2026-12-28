# Architecture — implemented pipeline and planned services
```mermaid
flowchart TD
  A[Olist CSVs] --> B[Ingestion and validation]
  B --> C[PostgreSQL]
  C --> D[Time-safe order features]
  D --> E[Chronological training and evaluation]
  E --> F[Frozen model and evaluation]
  F -. planned experiment tracking .-> K[MLflow]
  F -. planned .-> G[FastAPI]
  G -. planned .-> H[Streamlit operations dashboard]
  G -. planned .-> I[Prediction log and monitoring]
  I -. planned .-> J[Evaluation after labels mature]
```

| Directory | Purpose |
|---|---|
| data | Raw, interim and processed files kept local |
| sql | Schema, load scripts, order-grain feature/target queries |
| notebooks | EDA and baseline experiments; no business logic duplication |
| src/dastak | Reusable data, features, models, evaluation, monitoring |
| api | Prediction endpoints, request validation |
| dashboard | Operations workflow and risk queue |
| tests | Unit, data-quality and integration tests; synthetic fixtures |
| configs | Versioned non-secret config |
| artifacts | Generated models and metrics (local; document artifact release) |
| docs | Decisions, roadmap, data/feature contracts, model card |
| .github/workflows | GitHub Actions unit-test workflow (proposed; verify runs) |

V1 is one Python service and one dashboard, with a local PostgreSQL database. Introduce MLflow/FastAPI/Streamlit as implementation milestones. Avoid microservices and costly cloud infrastructure until there is a validated baseline.
