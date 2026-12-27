# Baseline training

Run from the repository root in PowerShell with the local database configured in `.env`.

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m dastak.train --daily-capacity 20
```

The entry point reads mature training and validation orders from PostgreSQL in a read-only transaction. It excludes test orders. The SQL follows [the split policy](SPLIT_POLICY.md). The model uses approval lag and cyclic approval hour and weekday features. Item aggregates remain excluded pending availability verification.

The training pipeline builds features, fits imputation and scaling on training data, then fits logistic regression. A constant-probability classifier provides a comparison. Validation reports average precision, Brier score, precision, recall and F1 at a fixed 0.5 threshold, plus daily capacity precision and recall. The threshold is not tuned in this run.

The default capacity of 20 reviews per day is a simulation assumption. The queue ranks labelled, mature validation orders by score, with order ID breaking ties. This approximates review capacity and can differ from a queue containing all approved orders. Constant-score capacity results depend on the tie-break rule.

Each run creates a new directory under `artifacts/baseline/` with `logistic_pipeline.joblib` and `validation_metrics.json`. These files remain local and are ignored by Git. Use `--output-dir` to select a new directory. Existing directories are refused. Load only trusted joblib files.

The saved pipeline accepts a DataFrame with `order_approved_at` and `order_purchase_timestamp` in source time. It produces probabilities through `predict_proba`. Keep the package and dependency versions compatible when loading it. The final test set remains reserved for a later evaluation after model selection and the observation cutoff are fixed.

Delivery time is a proxy for label maturity. The mature labelled cohort can favor faster deliveries and does not represent every approved order. These limitations also apply to the reported metrics.

## First validation run

Run `20261227T063105057941Z` used 60,454 training orders and 11,195 mature validation orders. Results are local validation measurements.

| Metric | Constant | Logistic regression |
|---|---:|---:|
| Average precision | 0.0248 | 0.0295 |
| Brier score | 0.02543 | 0.02560 |
| Precision at 0.5 | 0.0000 | 0.0000 |
| Recall at 0.5 | 0.0000 | 0.0000 |
| Recall at 20 reviews/day | 0.0899 | 0.1511 |
| Precision at 20 reviews/day | 0.0233 | 0.0392 |

The validation late rate was 2.48%. Logistic ranking improved average precision and capacity recall in this run, while its Brier score was slightly worse. The fixed 0.5 threshold identified no late orders. The constant model's capacity result depends on the ID tie-break. The test cohort was not evaluated.
