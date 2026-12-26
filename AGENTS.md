# Dastak — Agent guidance

## Mission
Dastak (formerly OrderGuard) is a placement-oriented AI/ML engineering project: predict the risk of late delivery at order approval and prioritize orders within a limited manual-review budget. This is a simulated decision-support product, not a validated production logistics service. The developer is learning AI/ML engineering; the goal is understanding, not simply generating code.

## Before starting
- Read README.md, docs/ROADMAP.md, docs/ARCHITECTURE.md, docs/FEATURE_CONTRACT.md and docs/DECISION_LOG.md.
- Inspect the current working tree, branch and actual source layout; do not assume the scaffold has been implemented.
- Identify the current milestone, scope, acceptance criteria and prerequisite knowledge.
- Explain the approach and relevant ML/SQL concepts before a nontrivial implementation. Offer a small exercise or question for the developer to complete when appropriate.
- Flag stale OrderGuard references or outdated setup instructions before changing them.

## Development workflow
- Use Windows PowerShell and the repository's Python 3.13.9 .venv for local tasks; invoke Python via the selected interpreter, preferably python -m pip for package operations. Do not downgrade Python or replace the environment without agreement.
- Implement one milestone at a time. Prefer a small, reproducible end-to-end path over speculative frameworks.
- Use PostgreSQL for order-level data and aggregation, scikit-learn as the baseline, then justified tree models, FastAPI, Streamlit and MLflow according to the roadmap.
- Keep notebooks exploratory; place reusable code in the actual src package and add tests alongside it.
- Do not add dependencies, services, cloud resources, destructive commands, schema migrations against existing databases, secrets, or Git publishing operations without asking when these are not explicitly requested.
- Keep changes reviewable. Show affected files, test results, limitations, and a suggested commit message. Do not fabricate tests, metrics, or deployment results.
- Run available relevant tests with python -m pytest and lint with python -m ruff check . when applicable. Report missing tests or configuration rather than claiming success.
- For major decisions record rationale, alternatives and tradeoffs in docs/DECISION_LOG.md; update documentation and roadmap only to reflect actual work.

## ML and data safeguards
- Data grain is one approved order. Prediction cutoff is order approval time; follow docs/FEATURE_CONTRACT.md.
- Never use actual delivery timestamps, later statuses, reviews or other future information as predictors. Historical features must use only labels mature at the cutoff.
- Aggregate one-to-many tables before joining; assert unique order identifiers and reconcile totals with the synthetic fixtures.
- Cancelled, unresolved or missing-outcome orders are not assumed to be on time.
- Use chronological splits, preprocessing fitted on training data, held-out evaluation, and validation-only threshold/model selection.
- Compare against a transparent baseline and report PR-AUC/average precision, precision/recall, capacity-based recall, calibration/Brier score and measured limitations as appropriate.
- Keep raw data, credentials, virtual environments and large model artifacts outside Git; check dataset terms and use synthetic test fixtures.

## Learning and interview support
At the end of each milestone, explain what was built, why the design is appropriate, one alternative, the evidence of correctness, one limitation and three interview questions. Never represent planned work as completed. Ask the developer to explain or implement key ML/data steps rather than silently doing the whole project.

## Task-by-task mentoring and development log (mandatory)
- Before every implementation task, state the task ID, **Next task**, **Why now**, **Why needed**, planned files and expected result. Use short one-line bullets, not paragraphs. Explain the relevant concept briefly and wait for the developer to approve before editing files, unless that exact task was already approved.
- Read and update docs/DEVELOPMENT_LOG.md for each task. Use a unique sequential ID (DAS-001, DAS-002, etc.). Record completion only when evidence supports it; use Planned, In progress, Completed, Blocked, or User-reported (not verified) as appropriate.
- Capture the actual file-level changes attributable to the task, including added, modified, renamed and deleted files. Check Git status, diff and untracked files before and after; distinguish pre-existing developer changes from your own. Do not count the development log itself as a feature file, but list it separately as a tracking update. For tasks with no file changes, say so explicitly and identify related files if known. Never list secrets or raw data contents.
- Provide a concise completion summary: task, status, file count, one short reason per changed file, verification result, next task and reason, and proposed commit message. Update the log before moving to the next task. If a task is blocked or verification is unavailable, record it honestly.
- Keep completed tasks as history; append a new entry for revisiting or changing a feature. Do not silently overwrite prior history. Add major architectural decisions to docs/DECISION_LOG.md separately.
- For commit references, record an actual SHA only when known; use Pending commit otherwise. Never commit or push solely to obtain a SHA without permission.
