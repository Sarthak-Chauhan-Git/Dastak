# Dastak logistic model v1

## Intended use

`dastak-logistic-v1` ranks approved orders for a simulated daily manual-review queue. It is a placement project and has no production validation. It predicts the late-delivery label among valid delivered orders. It cannot establish whether a review prevents a delay. Use scores for ranking, with up to 20 reviews per day.

The fitted pipeline uses approval-to-purchase lag, cyclical approval hour and weekday, and promised lead days. The promise is assumed to be the original purchase-time promise. The extract has no revision history. Preprocessing is fitted on 60,442 valid mature orders approved before 2018-04-01. Logistic regression uses `max_iter=1000` and seed 42. Model selection used April–May validation. No calibration was fitted.

The trusted local artifact is `artifacts/models/dastak_logistic_v1/pipeline.joblib`. Its adjacent manifest records hashes, versions and policy. Local training outputs are ignored by Git. The [public demo bundle](../deploy/README.md) includes the frozen v1 comparison model. See [the frozen policy](FROZEN_MODEL_POLICY.md) for reproduction and limitations.

## Data and boundaries

The local PostgreSQL data comes from the [Olist Brazilian E-Commerce dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). The extract version and snapshot time remain unverified. Check the dataset terms before redistribution. Raw data stays outside Git.

Late means the actual delivery calendar date exceeds the promised date. Delivery time is used only for labels and maturity checks. Orders with unknown outcomes remain in the review queue and are excluded from binary metrics. Approval-time inputs exclude final status and delivery timestamps. See [the feature contract](FEATURE_CONTRACT.md) for assumptions and [the split policy](SPLIT_POLICY.md) for boundaries.

Training used 60,442 orders before April 2018. Validation included 13,844 April–May approvals. The held-out period included 18,961 approvals. Reproduction commands are in the frozen policy. Live monitoring and production latency have not been measured.

## Held-out evaluation

The frozen artifact was evaluated on 18,961 approvals from 2018-06-01 to before 2018-10-01. The administrative observation cutoff is provisional and the extract snapshot time is unverified. Valid delivery before the cutoff is the label-availability proxy. There were 18,609 known outcomes, 669 late, and 352 unknown.

| Metric | Logistic | Training prior |
|---|---:|---:|
| Reviews | 1,725 | 1,725 |
| Known late selected | 90 | 35 |
| Observed yield per slot | 5.22% | 2.03% |
| Conditional recall | 13.45% | 5.23% |
| Conditional precision | 5.43% | 2.07% |
| Known-outcome average precision | 0.06202 | 0.03595 |
| Known-outcome Brier | 0.03511 | 0.03522 |

Logistic selected 1,657 known and 68 unknown outcomes. The mean score on known outcomes was 6.23%, against a 3.60% observed late rate. At 0.5 it found zero known late orders. Threshold precision is undefined because no known orders were predicted positive. Recall and F1 are zero. The ranking result is more useful for the stated queue. Calibration remains limited. Unknown outcomes can bias conditional metrics, and the constant baseline uses order-ID tie breaking. The daily batch assumes all arrivals for that day are available at review time.

See the [tabular holdout report](experiments/holdout_028/index.html), [metrics](experiments/holdout_028/metrics.csv) and [error slices](experiments/holdout_028/error_slices.csv). The holdout was used for final evaluation and must not be used to tune this version.

## Feature attribution

These are the fitted logistic coefficients on standardized features. Positive values increase log odds with other transformed inputs held fixed. The sine and cosine components describe a cycle jointly. Coefficients are associations and do not establish causes.

| Feature | Coefficient |
|---|---:|
| Approval lag hours | 0.1501 |
| Approval hour sine | -0.0842 |
| Approval hour cosine | 0.0144 |
| Approval weekday sine | -0.0142 |
| Approval weekday cosine | -0.0177 |
| Promised lead days | -0.0840 |

The modest recall leaves most known late orders outside the review queue. More approval-time features could help, subject to point-in-time verification and a fresh evaluation design.
