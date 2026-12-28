# Frozen model and final evaluation policy

## Model

Version `dastak-logistic-v1` uses logistic regression with `max_iter=1000` and seed 42. Fit the complete feature and preprocessing pipeline on valid, mature approvals before 2018-04-01. Validation through 2018-05-31 selected the candidate. Keep the training-only fit to preserve the evaluated policy. Inputs are approval and purchase timestamps and the promised delivery date. The original-promise assumption remains unverified.

The local artifact contains the fitted pipeline and a manifest with the model hash, source hashes, environment versions, training fingerprint and policy. Store it under ignored `artifacts/`. Load only trusted local joblib files. Hashes detect changes and do not authenticate untrusted files.

## Held-out policy

Evaluate approvals from 2018-06-01 inclusive to 2018-10-01 exclusive. The latter is a provisional administrative observation cutoff, chosen before opening the holdout. The extract snapshot time and status-recording times are unverified. Treat delivery time as a proxy for label availability. Known labels require a valid delivered outcome before the cutoff; delivery before approval is invalid. Other outcomes remain unknown.

Rank all approvals in daily batches using the frozen score and ascending order ID for ties. Review up to 20 per day. Compare against the training-prior constant with the same tie rule. Report observed known-late yield per slot, conditional recall and precision, coverage, average precision and Brier on known labels, and 0.5 threshold diagnostics. The threshold is descriptive. Scores are for ranking and are not calibrated probabilities for all approvals.

No model, feature, threshold or policy tuning uses the holdout. Missing outcomes and unequal follow-up can bias metrics. A daily batch assumes all arrivals for that day are available at review time. Historical outcomes cannot estimate the effect of intervention.

## Reproduce the scoring environment

The saved [holdout report](experiments/holdout_028/evaluation.json) records Python 3.13.9, pandas 3.1.2, scikit-learn 1.10.0 and joblib 1.6.0. These match the package versions in the committed lock snapshot. With that exact Python patch version, install `requirements-inference.txt` for local scoring or `requirements-test.txt` for the synthetic unit suite (both constrained by `requirements-lock.txt`). Do not weaken the artifact version checks to load a mismatched artifact.

From the repository root, `python -m pytest tests/unit/test_frozen_evaluation.py -q` tests the freeze/load and single-approval score on synthetic rows. It does not validate the historical artifact or query the held-out database. API serving remains a future milestone.

## Commands

Run from the repository root in PowerShell. The first command refuses an existing artifact directory. The second verifies the artifact and refuses an existing report directory before opening the holdout.

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m dastak.freeze_model
.\.venv\Scripts\python.exe -m dastak.evaluate_holdout
```

The evaluation creates its report directory before querying. If it fails, preserve the directory and investigate the failure before any repeat. Use the saved aggregate report for subsequent review.
