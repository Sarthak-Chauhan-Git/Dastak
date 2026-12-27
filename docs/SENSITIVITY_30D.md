# 30-day sensitivity benchmark

Run `20261227T085617611533Z` compares the existing evaluation policy with the proposed fixed 30-day subset. All models use the same approval features and promised lead feature, fixed parameters and chronological cutoffs. The final test cohort is excluded.

## Reproduce

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m dastak.sensitivity --days 30 --daily-capacity 20
```

Results are saved as `comparison.csv` and `comparison.json` in a new `artifacts/sensitivity/` run directory. The JSON includes model parameters and package versions.

## Cohorts

| Policy | Training orders / late | Validation orders / late |
|---|---:|---:|
| Original | 60,454 / 3,607 | 11,195 / 278 |
| Original train, fixed validation | 60,454 / 3,607 | 6,792 / 142 |
| Fixed 30 days | 54,467 / 1,473 | 6,792 / 142 |

The fixed subset requires a complete 30-day follow-up window before the cohort cutoff and a known delivery within that window. This selects a different population. The shared-validation scenario isolates the training-cohort change on the same validation rows.

## Validation results

| Policy | Model | Average precision | Recall at 20/day | Precision at 20/day | Brier |
|---|---|---:|---:|---:|---:|
| Original | Logistic | 0.03004 | 0.15827 | 0.04108 | 0.02569 |
| Original | Random forest | 0.02798 | 0.13309 | 0.03455 | 0.02643 |
| Original | Histogram gradient boosting | 0.02875 | 0.11511 | 0.02988 | 0.02674 |
| Original | Decision tree | 0.02670 | 0.11511 | 0.02988 | 0.02715 |
| Original | Constant | 0.02483 | 0.08993 | 0.02334 | 0.02543 |
| Original train, fixed validation | Logistic | 0.02790 | 0.17606 | 0.04464 | 0.02230 |
| Original train, fixed validation | Random forest | 0.02352 | 0.11268 | 0.02857 | 0.02305 |
| Original train, fixed validation | Decision tree | 0.02182 | 0.10563 | 0.02679 | 0.02361 |
| Original train, fixed validation | Histogram gradient boosting | 0.02163 | 0.09155 | 0.02321 | 0.02332 |
| Original train, fixed validation | Constant | 0.02091 | 0.07746 | 0.01964 | 0.02197 |
| Fixed 30 days | Histogram gradient boosting | 0.03958 | 0.16197 | 0.04107 | 0.02104 |
| Fixed 30 days | Decision tree | 0.03499 | 0.14085 | 0.03571 | 0.02078 |
| Fixed 30 days | Random forest | 0.03146 | 0.10563 | 0.02679 | 0.02078 |
| Fixed 30 days | Logistic | 0.03052 | 0.08451 | 0.02143 | 0.02088 |
| Fixed 30 days | Constant | 0.02091 | 0.07746 | 0.01964 | 0.02051 |

Histogram gradient boosting led the fixed-policy models on capacity recall in this run. On the same fixed validation rows, logistic recall fell from 17.61% to 8.45% when training also used the fixed policy. This is a sensitivity result, and 142 late validation orders limit confidence in the ranking.

Capacity is simulated on labelled rows. The comparison does not represent a full operational queue. Brier scores and average precision depend on class prevalence, so comparisons across different validation populations need care. The fixed subset favors deliveries within 30 days. Keep the existing policy unchanged until the intended outcome and evaluation population are agreed.
