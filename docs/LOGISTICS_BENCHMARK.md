# DAS-041 logistics model benchmark

This benchmark predates the [DAS-061 geography preview](REPORT/README.md). Its full logistic candidate remains available for comparison.

## Conclusion

Logistic regression is the provisional winner for daily review ranking. It selected
87 known late orders, compared with 40 for the frozen time-only model and 25 for
the constant baseline. This result is validation evidence, not a deployment
claim. The new model's scores remain poorly calibrated.

## Validation results

| Model | Known late selected | Observed yield | Conditional recall | Conditional precision | Average precision | Brier | Fit time |
|---|---:|---:|---:|---:|---:|---:|---:|
| Time-only logistic v1 | 40 | 3.45% | 14.39% | 4.39% | 0.0303 | 0.02575 | Frozen |
| Constant training prior | 25 | 2.16% | 8.99% | 2.84% | 0.0249 | 0.02546 | — |
| **Logistics logistic** | **87** | **7.50%** | **31.29%** | **10.93%** | **0.0894** | 0.02507 | 3.4 s |
| Random Forest | 74 | 6.38% | 26.62% | 9.70% | 0.0751 | 0.02503 | 10.5 s |
| Histogram gradient boosting | 79 | 6.81% | 28.42% | 9.68% | 0.0821 | 0.02554 | 5.9 s |
| MLP | 64 | 5.52% | 23.02% | 8.11% | 0.0636 | 0.02907 | 22.4 s |

Training used 60,442 mature orders before April 2018. Validation included all
13,844 April–May approvals, with 11,180 known outcomes, 2,664 unknown and 278
known late orders. Each day selected up to 20 orders, for 1,160 reviews.
Observed yield divides known late selections by all reviews. Conditional recall
divides by all known late orders. Conditional precision divides by reviewed orders
with known outcomes. Unknown outcomes consume slots and are excluded from
average precision and Brier calculations.

## Interpretation

- Logistic selected 87 of 278 known late orders. It still missed 191.
- Logistic selected 364 unknown outcomes. Missingness can bias comparisons.
- Logistic's mean score on known outcomes was 6.22% against a 2.49% observed
  late rate. Scores should be used for ranking and need calibration assessment.
- Random Forest had a slightly lower Brier score than logistic. Its ranking
  metrics were lower in this run.
- MLP reached its 40-epoch limit without convergence. Its training average
  precision was 0.3545 and validation average precision was 0.0636, suggesting
  overfitting. Further experiments could tune regularization and temporal
  early stopping.
- The difference from v1 includes new features and preprocessing changes.
  See the [subsequent ablation](LOGISTICS_DIAGNOSTICS.md) and [current report](REPORT/README.md).

## Method and limitations

Candidates used fixed configurations and seed 42. Each fitted its complete
preprocessing pipeline on training inputs. The neural network used two hidden
layers of 64 and 32 units. Its random internal early-stopping split was disabled.
Fit times include preprocessing and vary by machine. See the saved metrics for
parameters and prediction times.

Seller assignment and product snapshot timing remain unverified. The validation
period has been used in earlier work. The previously inspected holdout is not a
fresh confirmatory test. Obtain an independent future period before claiming
generalization. Daily ranking assumes the day's approvals are available together.

## Reproduce

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m dastak.benchmark_logistics --output artifacts/experiments/logistics_repeat
.\.venv\Scripts\python.exe -m dastak.benchmark_logistics --output artifacts/experiments/logistics_repeat --compare-v1-only
```

The original run is in `artifacts/experiments/logistics_das041`. It contains
trusted local model pipelines, validation scores and `metrics.json`. The command
refuses to overwrite an existing run. The unified workspace loads the saved candidates locally.

## DAS-061 robust-preprocessing experiment

The full logistic model scored the dashboard example with 52 units, no entered
weight or dimensions, same-day promise and unmapped ZIP distance at 0.000477%
(shown as 0.0%). The training 99.5th-percentile item count was 4, while this
input had 52. Weight and volume were missing in only 16 of 60,442 training
orders, so standardizing their rare missingness flags created extreme values.

DAS-061 caps item count at a training-fitted quantile and leaves binary clipping
and missingness indicators unscaled. It preserves the original artifacts and
adds **Full logistic · robust preprocessing (experimental)** to the workspace.
On the same reconstructed example, the candidate score was 33.27%. This is a
substantial change in response to out-of-range inputs, not evidence that 33.27%
is a calibrated real-world chance of lateness.

| Full logistic candidate | Known late selected | Observed yield | Average precision | Brier |
|---|---:|---:|---:|---:|
| Original DAS-041 | 87 | 7.50% | 0.08940 | 0.025071 |
| DAS-061 robust preprocessing | 84 | 7.24% | 0.08872 | 0.025089 |

Both use the same previously reused April–May validation period: 13,844 queued
orders, 11,180 known outcomes, 278 known late outcomes and 1,160 review slots.
The robust candidate is close but slightly worse on these ranking metrics, so
it remains an experimental alternative rather than replacing the original.
Neither result is independent confirmation. The order's actual dimensions and
weight were not entered, so the model still cannot know that the items are
physically large. ZIP-based route difficulty and probability calibration also
remain unresolved.

The prepared snapshot, benchmark and diagnostics are in
`artifacts/prepared/logistics_das061`,
`artifacts/experiments/logistics_das061`, and
`artifacts/experiments/logistics_das061_diagnostics`. These generated local
artifacts are ignored by Git.
