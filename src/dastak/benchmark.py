"""Compare classifiers on the same chronological development cohorts.

Run with PYTHONPATH=src: python -m dastak.benchmark
"""

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter

import pandas as pd
import psycopg
import sklearn
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from threadpoolctl import threadpool_limits

from .data.cohorts import fetch_development_cohorts
from .evaluation.metrics import evaluate_predictions
from .models.baseline import build_classifier_pipeline
from .train import TIMESTAMP_COLUMNS, split_development


def make_candidates():
    """Return fresh, fixed-parameter classifiers for a reproducible first comparison."""
    return {
        "constant": DummyClassifier(strategy="prior"),
        "logistic": LogisticRegression(max_iter=1000, random_state=42),
        "decision_tree": DecisionTreeClassifier(max_depth=8, min_samples_leaf=30, random_state=42),
        "random_forest": RandomForestClassifier(
            n_estimators=200, max_depth=12, min_samples_leaf=20, n_jobs=4, random_state=42
        ),
        "hist_gradient_boosting": HistGradientBoostingClassifier(
            max_iter=150, l2_regularization=1.0, random_state=42
        ),
    }


def benchmark_models(data, *, daily_capacity=20, candidates=None, include_promised_lead=False):
    """Fit each candidate on training only and score on validation only."""
    if daily_capacity < 1:
        raise ValueError("Daily capacity must be positive")
    train, validation = split_development(data)
    columns = [*TIMESTAMP_COLUMNS]
    if include_promised_lead:
        columns.append("order_estimated_delivery_date")
    x_train, x_val = train[columns], validation[columns]
    candidates = make_candidates() if candidates is None else candidates
    results = []
    parameters = {}
    with threadpool_limits(limits=4):
        for name, estimator in candidates.items():
            parameters[name] = estimator.get_params(deep=False)
            pipeline = build_classifier_pipeline(estimator, include_promised_lead=include_promised_lead)
            start = perf_counter()
            pipeline.fit(x_train, train.late)
            fit_seconds = perf_counter() - start
            probabilities = pipeline.predict_proba(x_val)[:, 1]
            scores = evaluate_predictions(validation.late, probabilities, validation.order_id,
                                          validation.order_approved_at, daily_capacity=daily_capacity)
            results.append({"model": name, "fit_seconds": fit_seconds, **scores})
    if not results:
        raise ValueError("At least one candidate is required")
    table = pd.DataFrame(results).sort_values(
        ["capacity_recall", "average_precision"], ascending=False, ignore_index=True
    )
    return table, parameters


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--daily-capacity", type=int, default=20)
    parser.add_argument("--promised-lead", action="store_true", help="Include promised lead days")
    parser.add_argument("--output-dir", type=Path, default=None)
    args = parser.parse_args(argv)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    output = args.output_dir or Path("artifacts/benchmarks") / stamp
    if output.exists():
        print("Output directory already exists; choose a new directory", file=sys.stderr)
        return 1
    try:
        data = fetch_development_cohorts()
        table, parameters = benchmark_models(data, daily_capacity=args.daily_capacity,
                                             include_promised_lead=args.promised_lead)
        output.mkdir(parents=True, exist_ok=False)
        table.to_csv(output / "comparison.csv", index=False)
        report = {"run_utc": stamp, "scikit_learn": sklearn.__version__,
                  "pandas": pd.__version__, "daily_capacity": args.daily_capacity,
                  "include_promised_lead": args.promised_lead,
                  "train_orders": int((data.cohort == "train").sum()),
                  "validation_orders": int((data.cohort == "validation").sum()),
                  "parameters": parameters, "results": table.to_dict(orient="records")}
        (output / "comparison.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    except (ValueError, OSError, psycopg.Error) as exc:
        print(f"Benchmark failed: {type(exc).__name__}", file=sys.stderr)
        return 1
    print(table[["model", "average_precision", "capacity_recall", "capacity_precision",
                 "brier", "fit_seconds"]].to_string(index=False))
    print(f"Saved comparison to {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
