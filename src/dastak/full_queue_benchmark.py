"""Compare fixed classifiers on every validation approval.

Run with PYTHONPATH=src: python -m dastak.full_queue_benchmark
"""

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import psycopg
import sklearn
from threadpoolctl import threadpool_limits

from .benchmark import make_candidates
from .data.cohorts import fetch_full_queue_development
from .evaluation.full_queue import evaluate_full_queue
from .models.baseline import build_classifier_pipeline
from .train import TIMESTAMP_COLUMNS


def split_full_queue(data):
    """Check chronological boundaries and keep unknown validation outcomes."""
    if data.empty or data.order_id.isna().any() or data.order_id.duplicated().any():
        raise ValueError("Unique nonempty order IDs are required")
    approved = pd.to_datetime(data.order_approved_at, format="mixed")
    expected = (approved < pd.Timestamp("2018-04-01")).map({True: "train", False: "validation"})
    if (approved.isna().any() or (approved >= pd.Timestamp("2018-06-01")).any()
            or not expected.equals(data.cohort)):
        raise ValueError("Invalid development cohort boundaries")
    if not data.late.dropna().isin([0, 1]).all():
        raise ValueError("Labels must be binary or missing")
    train = data.loc[data.cohort == "train"].copy()
    validation = data.loc[data.cohort == "validation"].copy()
    if set(train.late.dropna().unique()) != {0, 1} or train.late.isna().any() or validation.empty:
        raise ValueError("Training requires mature binary labels and validation requires approvals")
    return train, validation


def run_full_queue_benchmark(data, *, daily_capacity=20, candidates=None):
    """Fit on mature training rows and score all validation approvals."""
    if not isinstance(daily_capacity, int) or daily_capacity < 1:
        raise ValueError("Daily capacity must be a positive integer")
    train, validation = split_full_queue(data)
    columns = [*TIMESTAMP_COLUMNS, "order_estimated_delivery_date"]
    candidates = make_candidates() if candidates is None else candidates
    if not candidates:
        raise ValueError("At least one candidate is required")
    rows, parameters = [], {}
    with threadpool_limits(limits=4):
        for name, estimator in candidates.items():
            parameters[name] = estimator.get_params(deep=False)
            pipeline = build_classifier_pipeline(estimator, include_promised_lead=True)
            start = perf_counter()
            pipeline.fit(train[columns], train.late)
            fit_seconds = perf_counter() - start
            scores = pipeline.predict_proba(validation[columns])[:, 1]
            metrics = evaluate_full_queue(validation, scores, daily_capacity=daily_capacity)
            rows.append({"model": name, "fit_seconds": fit_seconds, **metrics})
    table = pd.DataFrame(rows).sort_values(
        ["observed_yield", "known_average_precision", "model"],
        ascending=[False, False, True], ignore_index=True, na_position="last",
    )
    return table, parameters


def write_report(output, table, parameters, *, daily_capacity, run_utc):
    """Write aggregate results to a new directory without order-level data."""
    output.mkdir(parents=True, exist_ok=False)
    table.to_csv(output / "comparison.csv", index=False)
    metadata = {
        "run_utc": run_utc, "daily_capacity": daily_capacity,
        "train_cutoff_exclusive": "2018-04-01", "validation_cutoff_exclusive": "2018-06-01",
        "features": "approval lag, cyclical approval time, promised lead days",
        "versions": {"python": sys.version.split()[0], "pandas": pd.__version__,
                     "scikit_learn": sklearn.__version__},
        "parameters": parameters,
        "results": json.loads(table.to_json(orient="records")),
    }
    (output / "comparison.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    for ax, column, title in zip(axes, ["observed_yield", "conditional_recall"],
                                 ["Known late per review slot", "Recall of known late orders"],
                                 strict=True):
        ax.barh(table.model, table[column])
        ax.set(title=title, xlabel="Fraction")
        ax.invert_yaxis()
    fig.tight_layout()
    fig.savefig(output / "comparison.png", dpi=160, bbox_inches="tight")
    plt.close(fig)
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Dastak full-queue benchmark</title><style>
body{{font:15px/1.5 system-ui,sans-serif;margin:32px;color:#20313b}}
table{{border-collapse:collapse;font-size:12px}}td,th{{padding:6px;border-bottom:1px solid #ccd7dc}}
img{{max-width:100%}} .scroll{{overflow-x:auto}}</style></head><body>
<h1>Dastak full-queue validation</h1><p>Run {run_utc}. Daily capacity {daily_capacity}.
Every validation approval is ranked. Outcomes are known only for valid deliveries before the cutoff.
Conditional metrics may be biased by missing outcomes. No test outcomes were used.</p>
<img src="comparison.png" alt="Observed yield and conditional recall by model">
<div class="scroll">{table.to_html(index=False, float_format=lambda x: f'{x:.5f}')}</div>
<p>Observed yield is known late orders selected divided by all reviews. Conditional recall is
known late orders selected divided by all known late orders. Average precision and Brier use
known outcomes only. The constant model uses deterministic order-ID tie breaking.</p></body></html>"""
    (output / "index.html").write_text(html, encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--daily-capacity", type=int, default=20)
    parser.add_argument("--output-dir", type=Path, default=None)
    args = parser.parse_args(argv)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    output = args.output_dir or Path("artifacts/full_queue") / stamp
    if output.exists():
        print("Output directory already exists; choose a new directory", file=sys.stderr)
        return 1
    try:
        data = fetch_full_queue_development()
        table, parameters = run_full_queue_benchmark(data, daily_capacity=args.daily_capacity)
        write_report(output, table, parameters, daily_capacity=args.daily_capacity, run_utc=stamp)
    except (ValueError, OSError, psycopg.Error) as exc:
        print(f"Full-queue benchmark failed: {type(exc).__name__}", file=sys.stderr)
        return 1
    print(table[["model", "observed_yield", "conditional_recall", "known_average_precision",
                 "known_brier", "reviewed_unknown", "fit_seconds"]].to_string(index=False))
    print(f"Saved aggregate report to {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
