"""Run validation-only calibration and error-slice diagnostics.

Run with PYTHONPATH=src: python -m dastak.calibration_analysis
"""

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import psycopg
import sklearn
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits

from .data.cohorts import fetch_full_queue_development
from .evaluation.calibration import PROBABILITY_EDGES, calibration_diagnostics
from .full_queue_benchmark import split_full_queue
from .models.baseline import build_classifier_pipeline
from .train import TIMESTAMP_COLUMNS


def run_diagnostics(data, *, daily_capacity=20):
    """Fit the fixed logistic and prior models on training, score validation."""
    train, validation = split_full_queue(data)
    columns = [*TIMESTAMP_COLUMNS, "order_estimated_delivery_date"]
    estimators = {"logistic": LogisticRegression(max_iter=1000, random_state=42),
                  "constant": DummyClassifier(strategy="prior")}
    overall, bins, slices = [], [], []
    with threadpool_limits(limits=4):
        for name, estimator in estimators.items():
            model = build_classifier_pipeline(estimator, include_promised_lead=True)
            model.fit(train[columns], train.late)
            probabilities = model.predict_proba(validation[columns])[:, 1]
            summary, bin_table, slice_table = calibration_diagnostics(
                validation, probabilities, daily_capacity=daily_capacity
            )
            overall.append({"model": name, **summary})
            bins.append(bin_table.assign(model=name))
            slices.append(slice_table.assign(model=name))
    return pd.DataFrame(overall), pd.concat(bins, ignore_index=True), pd.concat(slices, ignore_index=True)


def write_report(output, overall, bins, slices, *, daily_capacity, run_utc):
    """Write aggregate diagnostics to a new directory."""
    output.mkdir(parents=True, exist_ok=False)
    overall.to_csv(output / "overall.csv", index=False)
    bins.to_csv(output / "probability_bins.csv", index=False)
    slices.to_csv(output / "error_slices.csv", index=False)
    metadata = {"run_utc": run_utc, "daily_capacity": daily_capacity,
                "train_cutoff_exclusive": "2018-04-01", "validation_cutoff_exclusive": "2018-06-01",
                "probability_edges": PROBABILITY_EDGES, "threshold": 0.5,
                "versions": {"python": sys.version.split()[0], "pandas": pd.__version__,
                             "scikit_learn": sklearn.__version__}}
    (output / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    known_bins = bins.loc[bins.known > 0]
    for name, group in known_bins.groupby("model", sort=False):
        axes[0].plot(group.mean_risk, group.late_rate, marker="o", label=name)
        axes[1].plot(group.mean_risk, group.known, marker="o", label=name)
    maximum = max(0.1, float(known_bins[["mean_risk", "late_rate"]].max().max())) if len(known_bins) else 0.1
    axes[0].plot([0, maximum], [0, maximum], "k--", label="Perfect calibration")
    axes[0].set(title="Reliability on known outcomes", xlabel="Mean predicted risk", ylabel="Observed late rate")
    axes[1].set(title="Known outcomes per bin", xlabel="Mean predicted risk", ylabel="Orders", yscale="log")
    for ax in axes:
        ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(output / "calibration.png", dpi=160, bbox_inches="tight")
    plt.close(fig)
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Dastak calibration diagnostics</title><style>
body{{font:15px/1.5 system-ui,sans-serif;margin:32px;color:#20313b}}
table{{border-collapse:collapse;font-size:12px}}td,th{{padding:6px;border-bottom:1px solid #ccd7dc}}
img{{max-width:100%}} .scroll{{overflow-x:auto}}</style></head><body>
<h1>Dastak validation calibration</h1><p>Run {run_utc}. Daily capacity {daily_capacity}.
Probability metrics use known outcomes only. Queue selection includes all approvals.</p>
<img src="calibration.png" alt="Reliability and known bin counts">
<h2>Overall</h2><div class="scroll">{overall.to_html(index=False, float_format=lambda x: f'{x:.5f}')}</div>
<h2>Probability bins</h2><div class="scroll">{bins.to_html(index=False, float_format=lambda x: f'{x:.5f}')}</div>
<h2>Error slices</h2><div class="scroll">{slices.to_html(index=False, float_format=lambda x: f'{x:.5f}')}</div>
<p>Slice review counts come from the full daily queue. Unknown outcomes are excluded from
probability errors. Threshold counts use 0.5. Small bins and missing outcomes limit interpretation.</p>
</body></html>"""
    (output / "index.html").write_text(html, encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--daily-capacity", type=int, default=20)
    parser.add_argument("--output-dir", type=Path, default=None)
    args = parser.parse_args(argv)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    output = args.output_dir or Path("artifacts/calibration") / stamp
    if output.exists():
        print("Output directory already exists; choose a new directory", file=sys.stderr)
        return 1
    try:
        data = fetch_full_queue_development()
        overall, bins, slices = run_diagnostics(data, daily_capacity=args.daily_capacity)
        write_report(output, overall, bins, slices, daily_capacity=args.daily_capacity, run_utc=stamp)
    except (ValueError, OSError, psycopg.Error) as exc:
        print(f"Calibration analysis failed: {type(exc).__name__}", file=sys.stderr)
        return 1
    print(overall[["model", "mean_risk", "late_rate", "brier", "reviewed_late",
                   "threshold_tp", "threshold_fp"]].to_string(index=False))
    print(f"Saved aggregate diagnostics to {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
