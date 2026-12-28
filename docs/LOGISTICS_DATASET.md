
# Logistics dataset

## Source and grain

The local Olist CSVs are ingested into PostgreSQL. The logistics snapshot adds
customers, sellers, geolocation, products and category translations to the
existing orders and items. Payments and reviews are excluded from the model.
Source hashes and row counts are recorded in dastak_logistics.source_manifest.

The feature view produces one row per approved order. It aggregates items before
joining. ZIP coordinates are medians of valid source coordinates by prefix.
Distance is straight-line Haversine distance, not a road or terrain estimate.

## Feature groups

| Group | Inputs |
|---|---|
| Time | Approval lag, cyclic approval hour and weekday, promised lead days |
| Geography | Customer state, mean and maximum distance, coordinate coverage, cross-state fraction |
| Order | Item and seller counts, total price and freight |
| Product | Total weight and volume, category count and primary category |

Seller assignment, product attributes, location revisions and original promise
availability are unverified at approval. These are research snapshot assumptions.
See [feature contract](FEATURE_CONTRACT.md) for exclusions and label rules.

## Preparation

Training approvals precede 2018-04-01 and labels must be mature by that cutoff.
Validation approvals run from 2018-04-01 to before 2018-06-01. Unknown outcomes
remain in the validation queue. The active v3 snapshot separates raw inputs,
metadata, labels and fitted preprocessing. See [training pipeline](TRAINING_PIPELINE.md).

From the repository root, with local PostgreSQL configured and raw files present

~~~powershell
$env:PYTHONPATH = 'src;.'
.\.venv\Scripts\python.exe -m dastak.data.load_logistics --load
.\.venv\Scripts\python.exe -m dastak.data.prepare_training_pipeline --prepare-snapshot --output artifacts/prepared/logistics_v3_new
~~~

The loader refuses to overwrite a different snapshot. Preparation refuses an
existing output directory. The snapshot flag acknowledges the timing assumptions.
Run tests with python -m pytest and review tests/integration/03_logistics_quality.sql
against the loaded schema. The four error counts should be zero.
