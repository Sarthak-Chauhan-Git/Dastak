# Decision log
| Date | Decision | Rationale | Status |
|---|---|---|---|
| TBD | Train a binary delay classifier at approval time | Enables proactive review | Proposed |
| TBD | PostgreSQL, one output row per order | DBMS practice and correct joins | Proposed |
| TBD | Date-based label; unknown stays unknown | Avoid arbitrary time-of-day labels | Proposed |
| TBD | Chronological, as-of evaluation | Reflect realistic prediction timing | Proposed |
| TBD | Streamlit first | Keep UI quick, spend time on quality and ML engineering | Proposed |

Add your own evidence and reasons as you build. Revisit decisions when data contradicts assumptions.

## 2026-12-27 â€” Evaluate promised lead time

The published Olist field description identifies the estimate as communicated at purchase. Include calendar-day lead from approval as an opt-in benchmark feature. The extract lacks promise revision history, so the original-promise assumption remains unverified. Excluding the feature is the conservative alternative if that assumption cannot be supported. Item aggregates remain excluded until their timing is established.

## 2026-12-27 â€” Defer composition and geography features

The training audit found strong coverage and multi-seller orders. The extract lacks approval-time item and seller-assignment history. Exclude composition and geography from the model until point-in-time availability is supported. A future experiment could use an explicitly documented snapshot assumption, with separate results and limitations.

## 2026-12-27 â€” Evaluate fixed follow-up windows

**Proposed.** Use a 30-day window as a sensitivity analysis while retaining the current model policy. Fourteen days excludes many deliveries and 60 days leaves very few validation orders with complete follow-up. Fixed follow-up still selects orders delivered within the window. A longer validation period or an explicit gap is an alternative for evaluating longer horizons. See [the audit and proposal](BASELINE_RESEARCH.md#followup_policy).

## 2026-12-27 â€” Evaluate the full approval queue

**Proposed.** Rank all approvals in a daily batch, with 20 review slots and deterministic ties. Report outcome coverage and conditional metrics separately. Ranking only labelled orders can overstate operational performance. An online queue is an alternative that requires review-time and cancellation-event data. See [the policy](BASELINE_RESEARCH.md#operational_evaluation).

## 2026-12-27 â€” Retain logistic regression as the provisional candidate

The full validation queue benchmark favored logistic regression on observed yield and known-outcome average precision. The constant prior had a lower Brier score. Keep logistic as the candidate for calibration and error analysis, with tree models as comparators. The fixed parameters, missing outcomes and repeated validation use limit the conclusion. See [the benchmark](BASELINE_RESEARCH.md#full_queue_benchmark).

## 2026-12-27 â€” Use logistic scores provisionally for ranking

Validation diagnostics show overprediction on known outcomes and zero known positives at a 0.5 threshold. Retain capacity-based ranking for the provisional candidate. Defer calibration until a separate chronological calibration and evaluation policy is available. Missing outcomes limit interpretation. See [the analysis](BASELINE_RESEARCH.md#calibration_analysis).

## 2026-12-27 â€” Freeze logistic v1 and the held-out policy

Freeze the training-only logistic pipeline and evaluate it against the training prior. Retaining the original fit preserves the validation comparison. The exclusive 2018-10-01 observation cutoff is provisional because the extract snapshot time is unverified. Refitting on training plus validation is an alternative that would change the evaluated model. See [the frozen policy](FROZEN_MODEL_POLICY.md).

## 2026-12-28 - Separate experimental logistics snapshot

Use a separate additive PostgreSQL schema for the candidate geography and
product features. This preserves the frozen time-only pipeline. Seller
assignment and product timing are unverified, so the prepared matrices are
experimental. A production model requires point-in-time evidence. An
alternative is to retain only verified time features, which limits the
logistics relationships we can investigate.

## 2026-12-28 - Training pipeline and outlier policy

Fit preprocessing inside each chronological training fold. Preserve valid
extreme orders, cap selected skewed numeric features using training quantiles,
and retain cap indicators. Deleting extreme orders could discard important
late cases. Compare an unclipped alternative during validation. Scale numeric
features for regularized linear, neural and distance-based models, and skip
scaling for trees.

## 2026-12-28 - Provisional logistics model selection

**Proposed.** Prefer logistics logistic regression for further evaluation. It
selected 87 known late orders across 1,160 validation review slots, versus 40
for frozen time-only logistic and 79 for histogram boosting. Random Forest
had a slightly lower Brier score. The MLP had lower validation ranking quality
in this fixed run and reached its iteration limit. Keep the current deployed
artifact unchanged pending independent evaluation and feature-availability
verification. See the logistics benchmark report for coverage and limitations.

## 2026-12-28 - Experimental geography candidate

DAS-042 found time plus geography led the reused validation queue with 90
known late selections. Time plus customer state selected 82. Seller assignment
and location timing remain unverified. Retain the geography model as a
research preview and keep the deployed model unchanged. A customer-state-only
model is a safer alternative if seller timing cannot be established. No fresh
independent evaluation data is available locally.

## 2026-12-28 - Consolidate the local workspace

Use one Streamlit entrypoint that scores trusted local models directly. Retire the
time-only HTTP service and its separate dashboard to reduce maintenance. The
frozen time-only artifact remains a comparison candidate. A separate API could
be introduced later if external clients need it. Remove the superseded v2
prepared snapshot; retain raw sources, active v3 data and distinct experiment evidence.

## 2026-12-28 - Require fresh independent evidence

The existing Olist holdout was inspected during earlier development. Keep the
geography model as a research preview and evaluate it on a separately collected
cohort with documented point-in-time features. A guarded evaluator checks
schema, dates, overlap and artifact hashes. These checks cannot establish
independence on their own. See [the audit](INDEPENDENT_EVALUATION.md).

## 2026-12-28 â€” Keep a robust-preprocessing logistic candidate separate

The full logistic model extrapolated a 52-item order far outside the training
count range and standardized rare missing-measurement flags into extreme
values. Add training-fitted item-count clipping and preserve binary flags
without scaling. The reconstructed example moved from 0.000477% to 33.27%,
while validation ranking metrics were slightly lower (84 versus 87 known late
orders selected; average precision 0.08872 versus 0.08940). Keep the candidate
as an explicit experimental option instead of replacing the original model.
Log-transforming counts and adding a separate operational warning are
alternatives. A fresh independent cohort is still required; no score is
hard-coded or claimed calibrated.

## 2026-12-29 — Deploy from the public project repository

Use one GitHub repository and a standalone Render Dockerfile. A clean checkout
contains the curated model files and ZIP medians needed for inference. This
simplifies portfolio updates and makes the assets downloadable. A private
registry would limit direct downloads and require a separate publishing step.
The raw dataset and row-level experiment outputs stay local.

## 2026-12-29 — Make the demo reproducible from the workspace

Use the same synthetic CSV and validation path for the built-in example and uploaded files. The sample button is available only in an empty session to avoid overwriting user orders. A compact queue prioritizes ranking and review status. Session controls expose all columns. The alternative of always displaying 14 columns caused broken labels on a 1280 px screen.
