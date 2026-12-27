# Decision log
| Date | Decision | Rationale | Status |
|---|---|---|---|
| TBD | Train a binary delay classifier at approval time | Enables proactive review | Proposed |
| TBD | PostgreSQL, one output row per order | DBMS practice and correct joins | Proposed |
| TBD | Date-based label; unknown stays unknown | Avoid arbitrary time-of-day labels | Proposed |
| TBD | Chronological, as-of evaluation | Reflect realistic prediction timing | Proposed |
| TBD | Streamlit first | Keep UI quick, spend time on quality and ML engineering | Proposed |

Add your own evidence and reasons as you build. Revisit decisions when data contradicts assumptions.

## 2026-12-27 — Evaluate promised lead time

The published Olist field description identifies the estimate as communicated at purchase. Include calendar-day lead from approval as an opt-in benchmark feature. The extract lacks promise revision history, so the original-promise assumption remains unverified. Excluding the feature is the conservative alternative if that assumption cannot be supported. Item aggregates remain excluded until their timing is established.

## 2026-12-27 — Defer composition and geography features

The training audit found strong coverage and multi-seller orders. The extract lacks approval-time item and seller-assignment history. Exclude composition and geography from the model until point-in-time availability is supported. A future experiment could use an explicitly documented snapshot assumption, with separate results and limitations.

## 2026-12-27 — Evaluate fixed follow-up windows

**Proposed.** Use a 30-day window as a sensitivity analysis while retaining the current model policy. Fourteen days excludes many deliveries and 60 days leaves very few validation orders with complete follow-up. Fixed follow-up still selects orders delivered within the window. A longer validation period or an explicit gap is an alternative for evaluating longer horizons. See [the audit and proposal](FOLLOWUP_POLICY.md).

## 2026-12-27 — Evaluate the full approval queue

**Proposed.** Rank all approvals in a daily batch, with 20 review slots and deterministic ties. Report outcome coverage and conditional metrics separately. Ranking only labelled orders can overstate operational performance. An online queue is an alternative that requires review-time and cancellation-event data. See [the policy](OPERATIONAL_EVALUATION.md).

## 2026-12-27 — Retain logistic regression as the provisional candidate

The full validation queue benchmark favored logistic regression on observed yield and known-outcome average precision. The constant prior had a lower Brier score. Keep logistic as the candidate for calibration and error analysis, with tree models as comparators. The fixed parameters, missing outcomes and repeated validation use limit the conclusion. See [the benchmark](FULL_QUEUE_BENCHMARK.md).

## 2026-12-27 — Use logistic scores provisionally for ranking

Validation diagnostics show overprediction on known outcomes and zero known positives at a 0.5 threshold. Retain capacity-based ranking for the provisional candidate. Defer calibration until a separate chronological calibration and evaluation policy is available. Missing outcomes limit interpretation. See [the analysis](CALIBRATION_ANALYSIS.md).

## 2026-12-27 — Freeze logistic v1 and the held-out policy

Freeze the training-only logistic pipeline and evaluate it against the training prior. Retaining the original fit preserves the validation comparison. The exclusive 2018-10-01 observation cutoff is provisional because the extract snapshot time is unverified. Refitting on training plus validation is an alternative that would change the evaluated model. See [the frozen policy](FROZEN_MODEL_POLICY.md).
