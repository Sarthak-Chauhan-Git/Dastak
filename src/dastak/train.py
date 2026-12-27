"""Train and evaluate the first Dastak baseline on development cohorts.

Run with PYTHONPATH=src: python -m dastak.train
"""

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import joblib
import pandas as pd
import psycopg
import sklearn

from .data.cohorts import fetch_development_cohorts
from .evaluation.metrics import evaluate_predictions
from .models.baseline import build_baseline

TIMESTAMP_COLUMNS = ["order_approved_at", "order_purchase_timestamp"]


def split_development(data):
    """Validate the extracted development cohorts before fitting."""
    if data.empty or data.order_id.isna().any() or data.order_id.duplicated().any():
        raise ValueError("Development orders must be nonempty with unique IDs")
    if not data.cohort.isin(["train", "validation"]).all():
        raise ValueError("Only development cohorts are permitted")
    approved = pd.to_datetime(data.order_approved_at)
    expected = (approved < pd.Timestamp("2018-04-01")).map({True: "train", False: "validation"})
    if approved.isna().any() or (approved >= pd.Timestamp("2018-06-01")).any():
        raise ValueError("Approval outside development windows")
    if not expected.equals(data.cohort) or not data.late.isin([0, 1]).all():
        raise ValueError("Invalid cohort assignment or label")
    train = data.loc[data.cohort == "train"].copy()
    validation = data.loc[data.cohort == "validation"].copy()
    for cohort in (train, validation):
        if set(cohort.late.unique()) != {0, 1}:
            raise ValueError("Both classes are required in each development cohort")
    return train, validation


def train_baselines(data, *, daily_capacity=20):
    """Fit on training only and evaluate both baselines on validation."""
    if daily_capacity < 1:
        raise ValueError("Daily capacity must be positive")
    train, validation = split_development(data)
    x_train = train[TIMESTAMP_COLUMNS]
    x_val = validation[TIMESTAMP_COLUMNS]
    models = {"constant": build_baseline(constant=True), "logistic": build_baseline()}
    metrics = {}
    for name, model in models.items():
        model.fit(x_train, train.late)
        probabilities = model.predict_proba(x_val)[:, 1]
        metrics[name] = evaluate_predictions(validation.late, probabilities, validation.order_id,
                                             validation.order_approved_at, daily_capacity=daily_capacity)
    return models["logistic"], metrics, len(train)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--daily-capacity", type=int, default=20)
    parser.add_argument("--output-dir", type=Path, default=None,
                        help="New directory for artifacts; existing directories are refused")
    args = parser.parse_args(argv)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    output = args.output_dir or Path("artifacts/baseline") / stamp
    if output.exists():
        print("Output directory already exists; choose a new directory", file=sys.stderr)
        return 1
    try:
        data = fetch_development_cohorts()
        model, metrics, train_count = train_baselines(data, daily_capacity=args.daily_capacity)
        report = {
            "run_utc": stamp, "train_orders": train_count,
            "train_approval_before": "2018-04-01", "validation_approval_before": "2018-06-01",
            "label_maturity": "delivery timestamp strictly before each cohort cutoff",
            "features": "approval lag and cyclical approval hour/weekday",
            "threshold": 0.5, "daily_capacity": args.daily_capacity,
            "versions": {"python": sys.version.split()[0], "pandas": pd.__version__,
                         "scikit_learn": sklearn.__version__},
            "validation": metrics,
        }
        output.mkdir(parents=True, exist_ok=False)
        joblib.dump(model, output / "logistic_pipeline.joblib")
        (output / "validation_metrics.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    except (ValueError, OSError, psycopg.Error) as exc:
        # Database errors can contain connection details or source values.
        print(f"Training failed: {type(exc).__name__}", file=sys.stderr)
        return 1
    print(f"Saved fitted logistic pipeline and validation metrics to {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
