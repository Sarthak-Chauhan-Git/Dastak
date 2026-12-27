"""Compare existing and fixed-follow-up policies on development data.

Run with PYTHONPATH=src: python -m dastak.sensitivity --days 30
"""

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
import psycopg
import sklearn

from .benchmark import benchmark_models
from .data.cohorts import CUTOFFS, fetch_development_cohorts


def fixed_followup_subset(data, days=30):
    """Filter original-policy development rows to complete, observed windows."""
    if not isinstance(days, int) or days < 1:
        raise ValueError("Follow-up days must be a positive integer")
    if not data.cohort.isin(CUTOFFS).all():
        raise ValueError("Only development cohorts are permitted")
    approved = pd.to_datetime(data.order_approved_at)
    delivered = pd.to_datetime(data.order_delivered_customer_date)
    cutoff = pd.to_datetime(data.cohort.map(CUTOFFS))
    deadline = approved + pd.Timedelta(days=days)
    keep = (data.late.notna() & approved.notna() & delivered.notna()
            & (deadline <= cutoff) & (delivered >= approved) & (delivered < deadline))
    return data.loc[keep].copy()


def run_sensitivity(data, *, days=30, daily_capacity=20):
    """Compare policies, including a shared-validation comparison."""
    fixed = fixed_followup_subset(data, days)
    original_train = data.loc[data.cohort == "train"]
    fixed_validation = fixed.loc[fixed.cohort == "validation"]
    shared = pd.concat([original_train, fixed_validation], ignore_index=True)
    scenarios = {"original": data, "original_train_fixed_validation": shared, "fixed": fixed}
    tables = []
    parameters = None
    for name, rows in scenarios.items():
        table, parameters = benchmark_models(rows, daily_capacity=daily_capacity,
                                             include_promised_lead=True)
        table.insert(0, "policy", name)
        table.insert(1, "train_orders", int((rows.cohort == "train").sum()))
        table.insert(2, "train_late", int(rows.loc[rows.cohort == "train", "late"].sum()))
        tables.append(table)
    return pd.concat(tables, ignore_index=True), parameters


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--daily-capacity", type=int, default=20)
    parser.add_argument("--output-dir", type=Path, default=None)
    args = parser.parse_args(argv)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    output = args.output_dir or Path("artifacts/sensitivity") / stamp
    if output.exists():
        print("Output directory already exists; choose a new directory", file=sys.stderr)
        return 1
    try:
        data = fetch_development_cohorts()
        table, parameters = run_sensitivity(data, days=args.days, daily_capacity=args.daily_capacity)
        output.mkdir(parents=True, exist_ok=False)
        table.to_csv(output / "comparison.csv", index=False)
        report = {"run_utc": stamp, "days": args.days, "daily_capacity": args.daily_capacity,
                  "promised_lead": True, "scikit_learn": sklearn.__version__,
                  "pandas": pd.__version__, "parameters": parameters,
                  "results": table.to_dict(orient="records")}
        (output / "comparison.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    except (ValueError, OSError, psycopg.Error) as exc:
        print(f"Sensitivity run failed: {type(exc).__name__}", file=sys.stderr)
        return 1
    print(table.loc[table.model == "logistic", ["policy", "train_orders", "orders",
          "average_precision", "capacity_recall", "capacity_precision", "brier"]].to_string(index=False))
    print(f"Saved sensitivity comparison to {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
