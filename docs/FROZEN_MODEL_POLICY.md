# Frozen model and final evaluation policy

## Model

Version `dastak-logistic-v1` uses logistic regression with `max_iter=1000` and seed 42. Fit the complete feature and preprocessing pipeline on valid, mature approvals before 2018-04-01. Validation through 2018-05-31 selected the candidate. Keep the training-only fit to preserve the evaluated policy. Inputs are approval and purchase timestamps and the promised delivery date. The original-promise assumption remains unverified.

The local artifact contains the fitted pipeline and a manifest with the model hash, source hashes, environment versions, training fingerprint and policy. Store training outputs under ignored `artifacts/`. The curated [demo bundle](../deploy/README.md) includes a copy of the frozen comparison pipeline. Load only trusted local joblib files. Hashes detect changes and do not authenticate untrusted files.

## Held-out policy

Evaluate approvals from 2018-06-01 inclusive to 2018-10-01 exclusive. The latter is a provisional administrative observation cutoff, chosen before opening the holdout. The extract snapshot time and status-recording times are unverified. Treat delivery time as a proxy for label availability. Known labels require a valid delivered outcome before the cutoff; delivery before approval is invalid. Other outcomes remain unknown.

Rank all approvals in daily batches using the frozen score and ascending order ID for ties. Review up to 20 per day. Compare against the training-prior constant with the same tie rule. Report observed known-late yield per slot, conditional recall and precision, coverage, average precision and Brier on known labels, and 0.5 threshold diagnostics. The threshold is descriptive. Scores are for ranking and are not calibrated probabilities for all approvals.

No model, feature, threshold or policy tuning uses the holdout. Missing outcomes and unequal follow-up can bias metrics. A daily batch assumes all arrivals for that day are available at review time. Historical outcomes cannot estimate the effect of intervention.

## Commands

Run from the repository root in PowerShell. The first command refuses an existing artifact directory. The second verifies the artifact and refuses an existing report directory before opening the holdout.

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m dastak.freeze_model
.\.venv\Scripts\python.exe -m dastak.evaluate_holdout
```

The evaluation creates its report directory before querying. If it fails, preserve the directory and investigate the failure before any repeat. Use the saved aggregate report for subsequent review.
