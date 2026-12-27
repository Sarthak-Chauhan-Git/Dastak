# Fixed-follow-up evaluation policy — proposal

Audited 2026-12-27 on train and validation approvals. The existing split and trained models remain unchanged. This proposal measures feasibility and does not establish final test performance.

## Definition

For approval time `t`, horizon `H` days and cohort cutoff `C`, require `t + H <= C`. Training uses `C = 2018-04-01` and validation uses `C = 2018-06-01`. A label is observed within the window when the existing label is known and customer delivery is in `[t, t + H)`. Keep the existing calendar-date late definition. Delivery before approval is invalid and excluded.

Report three separate reasons for missing labels among full-follow-up orders

- Unknown label in the extract, including unresolved or non-delivered orders.
- Known delivery at or after the horizon.
- Invalid delivery before approval.

Orders without a complete window before `C` are excluded from this comparison and counted separately. The extract has no verified outcome-recording timestamp. Delivery is a proxy for label availability. All timestamps use the source's timezone-naive representation.

## Candidate comparison

| Horizon | Cohort | Full window / approvals | Observed / full window | Unknown | After window | Invalid | Observed late |
|---|---|---:|---:|---:|---:|---:|---:|
| 14 days | Train | 63,299 / 66,476 | 39,725 / 63,299 | 2,162 | 21,400 | 12 | 68 |
| 14 days | Validation | 11,608 / 13,844 | 8,702 / 11,608 | 236 | 2,655 | 15 | 19 |
| 30 days | Train | 59,494 / 66,476 | 54,467 / 59,494 | 2,045 | 2,970 | 12 | 1,473 |
| 30 days | Validation | 7,184 / 13,844 | 6,792 / 7,184 | 145 | 232 | 15 | 142 |
| 60 days | Train | 52,257 / 66,476 | 50,217 / 52,257 | 1,863 | 167 | 10 | 2,676 |
| 60 days | Validation | 161 / 13,844 | 155 / 161 | 6 | 0 | 0 | 14 |

## Recommendation

Use 30 days as a **provisional sensitivity analysis**. It retains enough validation approvals for an initial comparison and covers more deliveries than 14 days. Sixty days gives more follow-up per order but leaves only 161 validation approvals with complete windows under the existing cutoff. A longer validation period or an explicit gap would be needed for a useful 60-day comparison.

The observed-label subset can still favor fast deliveries. A 30-day analysis estimates performance among orders with a known delivery within 30 days; it does not measure performance across every approved order. Report censoring and class counts alongside metrics. Unknown and out-of-window outcomes must never become on-time labels. Consider a separate outcome/horizon design for the full operational queue before final evaluation. Fix the policy before examining test outcomes.

## Reproduce

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m dastak.analysis.fixed_followup
```

The [visual audit](EDA/fixed_followup/index.html) includes figures and a CSV of counts. The query is read-only and excludes test approvals.
