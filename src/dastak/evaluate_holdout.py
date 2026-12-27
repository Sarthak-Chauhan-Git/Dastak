"""Evaluate a verified frozen model on the final chronological holdout."""

import argparse
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import psycopg

from .data.cohorts import fetch_final_holdout
from .evaluation.calibration import calibration_diagnostics
from .evaluation.full_queue import evaluate_full_queue
from .models.frozen import INPUT_COLUMNS, POLICY, load_frozen_model


def evaluate_frozen(model, manifest, orders):
    """Score the entire holdout using fixed rules and a training-prior baseline."""
    if orders.empty or orders.order_id.isna().any() or orders.order_id.duplicated().any():
        raise ValueError("Unique nonempty holdout IDs are required")
    approved = pd.to_datetime(orders.order_approved_at, format="mixed")
    if (approved.isna().any() or (approved < pd.Timestamp(POLICY["holdout_start_inclusive"])).any()
            or (approved >= pd.Timestamp(POLICY["observation_cutoff_exclusive"])).any()):
        raise ValueError("Holdout approvals outside frozen boundaries")
    scores = model.predict_proba(orders[INPUT_COLUMNS])[:, 1]
    prior = np.full(len(orders), manifest["training_late_rate"])
    results, bins, slices = [], [], []
    for name, probabilities in (("logistic", scores), ("constant", prior)):
        metrics = evaluate_full_queue(orders, probabilities, daily_capacity=POLICY["daily_capacity"])
        summary, bin_table, slice_table = calibration_diagnostics(
            orders, probabilities, daily_capacity=POLICY["daily_capacity"]
        )
        tp, fp, fn = (summary[f"threshold_{key}"] for key in ("tp", "fp", "fn"))
        results.append({"model": name, **metrics, "known_mean_risk": summary["mean_risk"],
                        "known_late_rate": summary["late_rate"], "threshold": 0.5,
                        "threshold_tp": tp, "threshold_fp": fp, "threshold_fn": fn,
                        "threshold_precision": tp / (tp + fp) if tp + fp else None,
                        "threshold_recall": tp / (tp + fn) if tp + fn else None})
        bins.append(bin_table.assign(model=name))
        slices.append(slice_table.assign(model=name))
    return pd.DataFrame(results), pd.concat(bins, ignore_index=True), pd.concat(slices, ignore_index=True)


def write_report(output, results, bins, slices, manifest):
    """Write aggregate holdout results into the reserved output directory."""
    results.to_csv(output / "metrics.csv", index=False)
    bins.to_csv(output / "probability_bins.csv", index=False)
    slices.to_csv(output / "error_slices.csv", index=False)
    report = {"policy": manifest["policy"], "model_sha256": manifest["model_sha256"],
              "versions": manifest["versions"], "results": json.loads(results.to_json(orient="records"))}
    (output / "evaluation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    fig, axes = plt.subplots(1, 2, figsize=(9, 4))
    for ax, column, title in zip(axes, ("observed_yield", "conditional_recall"),
                                 ("Known late per review slot", "Recall of known late"), strict=True):
        ax.bar(results.model, results[column])
        ax.set(title=title, ylabel="Fraction")
    fig.tight_layout()
    fig.savefig(output / "holdout.png", dpi=160, bbox_inches="tight")
    plt.close(fig)
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Dastak held-out evaluation</title><style>
body{{font:15px/1.5 system-ui,sans-serif;margin:32px;color:#20313b}}
table{{border-collapse:collapse;font-size:12px}}td,th{{padding:6px;border-bottom:1px solid #ccd7dc}}
img{{max-width:100%}} .scroll{{overflow-x:auto}}</style></head><body>
<h1>Dastak held-out evaluation</h1><p>Frozen model {POLICY['model_version']}.
Approvals from {POLICY['holdout_start_inclusive']} to {POLICY['observation_cutoff_exclusive']} (exclusive).
Daily capacity {POLICY['daily_capacity']}. Unknown outcomes consume review slots and are excluded from binary metrics.</p>
<img src="holdout.png" alt="Observed yield and conditional recall">
<h2>Metrics</h2><div class="scroll">{results.to_html(index=False, float_format=lambda x: f'{x:.5f}')}</div>
<p>Observed yield counts known late selections per review. Conditional recall uses known late orders.
The snapshot time is unverified. Missing outcomes and maturity filtering can bias results.</p>
<h2>Probability bins</h2><div class="scroll">{bins.to_html(index=False, float_format=lambda x: f'{x:.5f}')}</div>
<h2>Error slices</h2><div class="scroll">{slices.to_html(index=False, float_format=lambda x: f'{x:.5f}')}</div>
</body></html>"""
    (output / "index.html").write_text(html, encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-dir", type=Path, default=Path("artifacts/models/dastak_logistic_v1"))
    parser.add_argument("--output-dir", type=Path, default=Path("docs/experiments/holdout_028"))
    args = parser.parse_args(argv)
    if args.output_dir.exists():
        print("Evaluation directory already exists; refusing to reopen holdout", file=sys.stderr)
        return 1
    try:
        model, manifest = load_frozen_model(args.model_dir)
        # Reserve the directory before opening the holdout, including on failure.
        args.output_dir.mkdir(parents=True, exist_ok=False)
        orders = fetch_final_holdout()
        results, bins, slices = evaluate_frozen(model, manifest, orders)
        write_report(args.output_dir, results, bins, slices, manifest)
    except (ValueError, OSError, KeyError, psycopg.Error) as exc:
        print(f"Held-out evaluation failed: {type(exc).__name__}", file=sys.stderr)
        return 1
    print(results[["model", "orders", "known_outcomes", "reviewed_known_late", "observed_yield",
                   "conditional_recall", "known_average_precision", "known_brier"]].to_string(index=False))
    print(f"Saved aggregate evaluation to {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
