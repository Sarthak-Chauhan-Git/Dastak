# Classifier benchmarking

Run from the repository root in PowerShell with the local PostgreSQL connection configured.

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m dastak.benchmark --daily-capacity 20
```

The benchmark compares a constant prior, logistic regression, a decision tree, a random forest and histogram gradient boosting. All use the same approval-time features, training-only preprocessing and chronological cohorts. Parameters are fixed for this first comparison. The test cohort is excluded.

Results are saved to a new directory under `artifacts/benchmarks/` as `comparison.csv` and `comparison.json`. The JSON records parameters and library versions. Use `--output-dir` for a different new directory. Existing directories are refused. Training time is measured on the current machine and can vary.

The table is ordered by recall at daily review capacity, then average precision. Review precision, Brier score and training time alongside that ranking. Capacity is simulated on mature labelled validation orders, which can differ from the full operational queue. Constant-model ties are broken by order ID. The fixed 0.5 threshold metrics are also recorded.

Add `--promised-lead` to include the audited promised lead time feature. The default preserves the original feature set for comparison. The JSON records whether the feature was enabled. See [feature availability](FEATURE_CONTRACT.md) for the assumption about the original promise.

These results support candidate selection. Repeated comparisons can overfit validation, so reserve the final test cohort until the model and evaluation policy are fixed. Additional approval-time features still need verification before inclusion.

## First benchmark

Run `20261227T070608814203Z` used 60,454 training orders and 11,195 mature validation orders. Daily capacity was 20. Fit times are specific to this machine.

| Model | Average precision | Recall at capacity | Precision at capacity | Brier | Fit seconds |
|---|---:|---:|---:|---:|---:|
| Logistic regression | 0.0295 | 0.1511 | 0.0392 | 0.02560 | 0.14 |
| Random forest | 0.0275 | 0.1331 | 0.0345 | 0.02653 | 5.97 |
| Histogram gradient boosting | 0.0255 | 0.1187 | 0.0308 | 0.02636 | 0.62 |
| Decision tree | 0.0250 | 0.1151 | 0.0299 | 0.02844 | 0.36 |
| Constant prior | 0.0248 | 0.0899 | 0.0233 | 0.02543 | 0.26 |

Logistic regression led the candidates on capacity recall and average precision in this run. The constant prior had the lowest Brier score. The validation late rate was 2.48%, and the maturity filter can bias this cohort. Keep logistic regression as the current reference while investigating additional verified approval-time features. These results do not establish final test performance.

## Promised-lead comparison

Run `20261227T071046360521Z` used `--promised-lead` with the same 60,454 training and 11,195 validation orders. The additional feature is calendar days from approval to the promised delivery date. See the availability assumption in [the feature contract](FEATURE_CONTRACT.md).

| Model | Average precision | Recall at capacity | Precision at capacity | Brier | Fit seconds |
|---|---:|---:|---:|---:|---:|
| Logistic regression | 0.0300 | 0.1583 | 0.0411 | 0.02569 | 0.25 |
| Random forest | 0.0280 | 0.1331 | 0.0345 | 0.02643 | 5.89 |
| Histogram gradient boosting | 0.0287 | 0.1151 | 0.0299 | 0.02674 | 0.70 |
| Decision tree | 0.0267 | 0.1151 | 0.0299 | 0.02715 | 0.53 |
| Constant prior | 0.0248 | 0.0899 | 0.0233 | 0.02543 | 0.32 |

Logistic regression improved from 0.1511 to 0.1583 capacity recall and from 0.0295 to 0.0300 average precision. Its Brier score worsened slightly. This small validation difference does not establish a durable improvement. The final test cohort remains reserved.
