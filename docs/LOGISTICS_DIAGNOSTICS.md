# DAS-042 logistics diagnostics

This is the historical DAS-042 run. The [current DAS-061 preview](REPORT/README.md) selected 93 known late orders, compared with 90 here.

## Feature ablation

All models use the same mature training cohort and April–May validation queue.
Each logistic pipeline is fitted separately with the same settings and preprocessing
policy. Geography includes customer state, ZIP-derived distances and cross-state
fraction. Seller-derived fields are experimental snapshots.

| Features | Known late selected | Observed yield | Known AP | Known Brier |
|---|---:|---:|---:|---:|
| Time | 39 | 3.36% | 0.0306 | 0.02585 |
| Time + customer state | 82 | 7.07% | 0.0793 | 0.02513 |
| **Time + geography** | **90** | **7.76%** | **0.0937** | **0.02494** |
| Time + order + product | 39 | 3.36% | 0.0388 | 0.02629 |
| Time + geography + order | 87 | 7.50% | 0.0908 | 0.02504 |
| Full | 87 | 7.50% | 0.0894 | 0.02507 |

There were 1,160 review slots and 278 known late orders. These are exploratory
comparisons on a reused validation period. A paired day-block bootstrap estimated
the time+geography yield gain over time+customer state at 0.69 percentage points,
with a 95% interval of 0.17–1.29 points. This interval does not account for
feature selection or unknown-outcome bias.

Product and order features did not improve the full model's observed yield over
time+geography. The saved time+geography model is an experimental preview candidate.

## Calibration and missing outcomes

For the full logistic model, a sigmoid fitted on 4,279 April outcomes mature
before May was evaluated on May. Known-outcome Brier improved from 0.01276 to
0.00879. The mean calibrated score was 1.58% against an observed 0.86% among
known May outcomes. Ranking was unchanged. This experiment does not calibrate
the time+geography preview model.

Of 13,844 validation approvals, 2,664 had no mature label by June 1. April
had 229 unknown of 6,778 approvals, and May had 2,435 of 7,066. The full model
selected 364 unknowns in 1,160 review slots. Later approvals have less follow-up.
Unknown outcomes cannot be assumed on time. Their true outcomes are unavailable
under this policy, so the direction and size of selection bias cannot be measured.

## Availability and independent evaluation

Customer location is plausibly known at checkout. Seller assignment, location
revisions and product snapshot timing are not recorded in the extract. ZIP
coordinates approximate origin and destination. Actual warehouse and road
information is absent. The seller-dependent preview requires an approval-time
seller assignment in a real integration.

The prior holdout was already inspected during v1 development. No fresh
independent dataset is available in the repository. Final model freezing and
production promotion remain pending independent evaluation and source evidence.

## Reproduce

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m dastak.diagnose_logistics --output artifacts/experiments/logistics_das042_repeat
```

The saved run is in `artifacts/experiments/logistics_das042_final`. It contains
`diagnostics.json`, validation scores, a preview pipeline and its hash manifest.
The command refuses to overwrite an existing output directory.
