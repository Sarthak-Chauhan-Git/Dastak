# Operational evaluation policy

## Scope

Score every approved order using only information available at approval. Simulate a daily batch review at the end of the approval day, with a capacity of 20 orders. Rank by descending risk, then ascending order ID for ties. Review all orders when fewer than 20 arrive. Each order consumes one slot. This is a provisional capacity assumption and does not simulate immediate review on arrival.

The source timestamps have no timezone. Use their stored calendar dates consistently. A production queue needs a defined business timezone, arrival and review timestamps, and a policy for orders already canceled at review time. The extract does not provide cancellation event times, so do not remove orders using final status.

## Outcomes and coverage

For delivered orders with a valid promise and delivery timestamp, late means the delivery date exceeds the promised date. A delivery before approval is invalid. For the development audit, a valid delivery must occur before the cohort cutoff. Training uses 2018-04-01 and validation uses 2018-06-01 as exclusive cutoffs. Deliveries at or after the cutoff are not yet observed at that cutoff. Canceled, unavailable, invalid and other unknown orders have no binary label. Final cancellation and unavailable statuses are descriptive extract values with unknown event timing.

Keep every approval in the ranking population. Do not label unknown orders as on time or remove them before selecting reviews. Report all approval and selected counts, known outcomes and their coverage, and the unknown categories. For known late orders selected (TP), report TP divided by all review slots used as observed yield, TP divided by selected orders with known labels as conditional precision, and TP divided by all known late orders as conditional recall. Report undefined ratios when a denominator is zero. Conditional metrics can be biased by missing outcomes. Calculate average precision and Brier score only on known outcomes and disclose that population. No full-queue binary accuracy or recall is identifiable from these labels alone.

## Development coverage

| Cohort | Approvals | Known late | Known on time | Delivered after cutoff | Invalid | Canceled in extract | Unavailable in extract | Other unknown | Review slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Train | 66,476 | 3,607 | 56,835 | 3,778 | 12 | 357 | 558 | 1,329 | 9,036 |
| Validation | 13,844 | 278 | 10,902 | 2,384 | 15 | 38 | 22 | 205 | 1,160 |

The validation known-outcome coverage is 11,180 / 13,844 (80.76%). The audit has no model scores and therefore cannot establish review yield. See the [visual audit](EDA/operational_queue/index.html) and [counts](EDA/operational_queue/coverage.csv).

Run the read-only audit from the repository root with `PYTHONPATH=src` and `python -m dastak.analysis.operational_coverage`. On PowerShell set `$env:PYTHONPATH='src'` first. It queries development approvals only. The existing labelled-cohort benchmarks remain unchanged and cannot be interpreted as full-queue results.

## Limitations

An end-of-day batch uses all arrivals that day for ranking, so it measures a daily planning scenario. An online queue requires a separate sequential policy. Historical outcomes also do not establish whether reviewing an order would prevent a delay. A future evaluation needs event timestamps and explicit outcomes for cancellations and unresolved orders.
