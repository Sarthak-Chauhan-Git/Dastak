# PostgreSQL workflow

Apply the numbered schema and feature scripts in order to a suitable local database after reviewing them. Use the Python loaders for ingestion. See docs/LOGISTICS_DATASET.md for the logistics snapshot and docs/FEATURE_CONTRACT.md for the order-grain and label rules.

Run SQL quality checks against the appropriate loaded schema. Aggregate each one-to-many relation before joining. Do not treat unknown outcomes as on-time. Never commit credentials or raw data.
