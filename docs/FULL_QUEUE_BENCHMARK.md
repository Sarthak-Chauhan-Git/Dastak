# Full-queue validation benchmark

## Method

The five fixed-parameter candidates use the same approval lag, cyclical approval time and promised lead features. The promised date is assumed to be the original promise, as documented in the feature contract. Training uses 60,442 valid deliveries observed before 2018-04-01. The prior benchmark included 12 additional deliveries before approval, which this run excludes as invalid.

Validation includes all 13,844 approvals from April and May 2018. Only valid deliveries observed before 2018-06-01 receive a label. There are 11,180 known outcomes, including 278 late orders. Each day selects up to 20 orders by score, with order ID breaking ties. The total is 1,160 reviews. Preprocessing is fitted on training only. No final test outcomes are queried.

## Results

| Model | Known late selected | Observed yield | Conditional recall | Known average precision | Known Brier |
|---|---:|---:|---:|---:|---:|
| Logistic regression | 40 | 3.45% | 14.39% | 0.03031 | 0.02575 |
| Random forest | 33 | 2.84% | 11.87% | 0.02728 | 0.02647 |
| Histogram gradient boosting | 32 | 2.76% | 11.51% | 0.02834 | 0.02685 |
| Decision tree | 30 | 2.59% | 10.79% | 0.02664 | 0.02686 |
| Constant prior | 25 | 2.16% | 8.99% | 0.02487 | 0.02546 |

Observed yield divides known late selections by all reviews. Conditional recall divides them by all known late orders. Logistic selected 912 known and 248 unknown outcomes, giving conditional precision of 40 / 912 = 4.39%. Unknown outcomes are not counted as on time. Constant scores use deterministic ID tie breaking, so their queue result is one ordering of tied orders.

Logistic regression leads on observed yield and known-outcome average precision. The constant prior has the lowest Brier score, so probability quality needs further examination. Logistic is the provisional candidate for further validation. Missing outcomes can bias conditional metrics, and the results do not establish the effect of reviewing an order. Repeated use of validation can also overfit selection.

## Reproduce

From the repository root in PowerShell:

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m dastak.full_queue_benchmark --daily-capacity 20
```

The default writes to a new timestamped directory under `artifacts/full_queue/`. Use `--output-dir` for another new directory. The recorded run is in [the visual report](experiments/full_queue_025/index.html), [CSV](experiments/full_queue_025/comparison.csv) and [JSON](experiments/full_queue_025/comparison.json). The JSON records parameters and versions. Runtime varies by machine.
