"""Audit candidate equal-follow-up windows without fitting a model.

Run with PYTHONPATH=src: python -m dastak.analysis.fixed_followup
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import psycopg

from .label_maturity import CUTOFFS, fetch_diagnostic_orders

HORIZONS = (14, 30, 60)


def audit_windows(raw, horizons=HORIZONS):
    """Count complete follow-up and observed labels at each fixed horizon."""
    if raw.empty or raw.order_id.isna().any() or raw.order_id.duplicated().any():
        raise ValueError("Unique development order IDs are required")
    if not horizons or any(not isinstance(h, int) or h < 1 for h in horizons):
        raise ValueError("Horizons must be positive integer days")
    approved = pd.to_datetime(raw.order_approved_at, format="mixed")
    delivered = pd.to_datetime(raw.order_delivered_customer_date, format="mixed")
    if approved.isna().any() or (approved >= CUTOFFS["validation"]).any():
        raise ValueError("Only development-period approvals are permitted")
    if not raw.late.dropna().isin([0, 1]).all() or (raw.late.notna() & delivered.isna()).any():
        raise ValueError("Known binary labels require delivery timestamps")
    cohort = pd.Series(np.where(approved < CUTOFFS["train"], "train", "validation"), index=raw.index)
    cutoff = pd.to_datetime(cohort.map(CUTOFFS))
    rows = []
    for days in horizons:
        deadline = approved + pd.Timedelta(days=days)
        complete = deadline <= cutoff
        known = raw.late.notna()
        invalid = known & (delivered < approved)
        observed = complete & known & (delivered >= approved) & (delivered < deadline)
        for name in CUTOFFS:
            group = cohort == name
            n_complete = int((group & complete).sum())
            n_observed = int((group & observed).sum())
            rows.append({"cohort": name, "days": days, "orders": int(group.sum()),
                         "complete_followup": n_complete,
                         "incomplete_followup": int((group & ~complete).sum()),
                         "observed_label": n_observed,
                         "unknown_label": int((group & complete & ~known).sum()),
                         "delivery_after_window": int((group & complete & known & (delivered >= deadline)).sum()),
                         "invalid_delivery": int((group & complete & invalid).sum()),
                         "observed_late": int((group & observed & raw.late.eq(1).fillna(False)).sum()),
                         "label_coverage": n_observed / n_complete if n_complete else np.nan})
    return pd.DataFrame(rows)


def write_report(table, output):
    figures = output / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    table.to_csv(output / "window_audit.csv", index=False)
    pivot = table.pivot(index="days", columns="cohort", values="complete_followup")
    totals = table.drop_duplicates("cohort").set_index("cohort").orders
    fig, ax = plt.subplots(figsize=(7, 4))
    pivot.div(totals, axis=1).mul(100).plot.bar(ax=ax, rot=0, color=["#287c83", "#d66c42"])
    ax.set(title="Orders with a full follow-up window", xlabel="Window (days)", ylabel="Percent of cohort")
    fig.tight_layout()
    fig.savefig(figures / "full_followup.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(7, 4))
    table.pivot(index="days", columns="cohort", values="label_coverage").mul(100).plot.bar(
        ax=ax, rot=0, color=["#287c83", "#d66c42"]
    )
    ax.set(title="Labels observed within the window", xlabel="Window (days)",
           ylabel="Percent of full-follow-up orders", ylim=(0, 100))
    fig.tight_layout()
    fig.savefig(figures / "label_coverage.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Dastak fixed-follow-up audit</title><style>
body{{font:16px/1.5 system-ui,sans-serif;max-width:1100px;margin:40px auto;padding:0 20px;color:#20313b}}
h1,h2{{color:#185e65}} img{{max-width:100%}} table{{border-collapse:collapse;font-size:13px}}
td,th{{padding:6px;border-bottom:1px solid #ccd7dc}}</style></head><body>
<h1>Dastak · Fixed-follow-up audit</h1>
<p>Train and validation approvals only. Each order must have a full window before its cohort cutoff.
An observed label requires delivery within that window. Unknown and out-of-window outcomes remain censored.</p>
<h2>Candidate windows</h2>{table.round(4).to_html(index=False, border=0)}
<p>Coverage uses full-follow-up orders as the denominator. Invalid delivery times are excluded.
The extract lacks a verified outcome-recording timestamp, so delivery time is a proxy.</p>
<img src="figures/full_followup.png" alt="Full follow-up by horizon">
<img src="figures/label_coverage.png" alt="Label coverage by horizon">
<h2>Interpretation</h2><p>Longer windows allow more labels to mature but exclude more recent approvals.
The remaining observed-label cohort can still be biased toward faster deliveries.
Use these diagnostics to assess feasibility and report censoring. Keep test outcomes reserved.</p>
<p>See <a href="../../BASELINE_RESEARCH.md#followup_policy">the proposed policy</a> for the 30-day candidate and limitations.</p>
</body></html>"""
    (output / "index.html").write_text(html, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("docs/EDA/fixed_followup"))
    args = parser.parse_args()
    try:
        table = audit_windows(fetch_diagnostic_orders())
        write_report(table, args.output)
    except (ValueError, OSError, psycopg.Error) as exc:
        print(f"Audit failed: {type(exc).__name__}")
        return 1
    print(f"Fixed-follow-up audit written to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
