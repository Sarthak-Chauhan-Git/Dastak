"""Diagnose maturity filtering in train/validation cohorts only.

Run with PYTHONPATH=src: python -m dastak.analysis.label_maturity
Retrospective outcomes are diagnostic and must never enter model fitting.
"""

import argparse
import os
from pathlib import Path
from urllib.parse import urlsplit

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import psycopg
from dotenv import dotenv_values

from ..data.cohorts import CUTOFFS

QUERY = """
SELECT o.order_id, o.order_approved_at, o.order_delivered_customer_date, l.late
FROM dastak.orders AS o
JOIN dastak.order_labels AS l USING (order_id)
WHERE o.order_approved_at < timestamp '2018-06-01'
"""


def fetch_diagnostic_orders():
    """Read development-period outcomes for retrospective diagnosis only."""
    url = os.environ.get("DATABASE_URL") or dotenv_values(".env").get("DATABASE_URL", "")
    url = url.replace("postgresql+psycopg://", "postgresql://", 1)
    if urlsplit(url).hostname not in {"localhost", "127.0.0.1", "::1"}:
        raise ValueError("A local PostgreSQL connection is required")
    with psycopg.connect(url, connect_timeout=5) as conn:
        conn.execute("SET TRANSACTION READ ONLY")
        conn.execute("SET LOCAL statement_timeout = '60s'")
        with conn.cursor() as cursor:
            cursor.execute(QUERY)
            return pd.DataFrame(cursor.fetchall(), columns=[col.name for col in cursor.description])


def classify_maturity(raw):
    """Mark labels mature at each cohort's cutoff, retaining unknown outcomes."""
    if raw.empty or raw.order_id.isna().any() or raw.order_id.duplicated().any():
        raise ValueError("Unique development order IDs are required")
    data = raw.copy()
    approved = pd.to_datetime(data.order_approved_at, format="mixed")
    delivered = pd.to_datetime(data.order_delivered_customer_date, format="mixed")
    if approved.isna().any() or (approved >= CUTOFFS["validation"]).any():
        raise ValueError("Only development-period approvals are permitted")
    if not data.late.dropna().isin([0, 1]).all():
        raise ValueError("Labels must be binary or unknown")
    if (data.late.notna() & delivered.isna()).any():
        raise ValueError("Known labels require delivery timestamps")
    data["cohort"] = np.where(approved < CUTOFFS["train"], "train", "validation")
    cutoff = pd.to_datetime(data.cohort.map(CUTOFFS))
    data["mature"] = data.late.notna() & (delivered < cutoff)
    data["month"] = approved.dt.to_period("M").astype(str)
    return data


def summarize(data, group="cohort"):
    """Summarize known, mature and excluded outcomes for each group."""
    rows = []
    for name, part in data.groupby(group, sort=True):
        known = part.late.notna()
        mature = part.mature
        late = part.late.eq(1).fillna(False)
        ontime = part.late.eq(0).fillna(False)
        def rate(numerator, denominator):
            return float(numerator / denominator) if denominator else np.nan
        rows.append({"group": name, "orders": len(part), "unknown": int((~known).sum()),
                     "known": int(known.sum()), "mature": int(mature.sum()),
                     "known_after_cutoff": int((known & ~mature).sum()),
                     "known_late": int(late.sum()), "mature_late": int((late & mature).sum()),
                     "known_late_rate": rate(late.sum(), known.sum()),
                     "mature_late_rate": rate((late & mature).sum(), mature.sum()),
                     "late_retained": rate((late & mature).sum(), late.sum()),
                     "ontime_retained": rate((ontime & mature).sum(), ontime.sum())})
    return pd.DataFrame(rows).set_index("group")


def generate_report(data, output):
    """Write aggregate tables and presentation-ready diagnostic figures."""
    figures = output / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    summary = summarize(data).reindex(["train", "validation"])
    monthly = summarize(data, "month")
    fig, ax = plt.subplots(figsize=(7, 4))
    summary[["known_late_rate", "mature_late_rate"]].mul(100).rename(columns={
        "known_late_rate": "All known in extract", "mature_late_rate": "Mature by cutoff"
    }).plot.bar(ax=ax, color=["#287c83", "#d66c42"], rot=0)
    ax.set(title="Late rate changes under maturity filtering", ylabel="Late orders (%)", xlabel="Cohort")
    fig.tight_layout()
    fig.savefig(figures / "late_rates.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(7, 4))
    summary[["ontime_retained", "late_retained"]].mul(100).rename(columns={
        "ontime_retained": "On time", "late_retained": "Late"
    }).plot.bar(ax=ax, color=["#287c83", "#d66c42"], rot=0)
    ax.set(title="Known labels retained before cutoff", ylabel="Retained within class (%)", xlabel="Cohort")
    fig.tight_layout()
    fig.savefig(figures / "retention.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(10, 4))
    monthly[["known_late_rate", "mature_late_rate"]].mul(100).rename(columns={
        "known_late_rate": "All known in extract", "mature_late_rate": "Mature by cutoff"
    }).plot(ax=ax, color=["#287c83", "#d66c42"])
    ax.set(title="Late rate by approval month", ylabel="Late orders (%)", xlabel="Approval month")
    ax.tick_params(axis="x", rotation=60)
    fig.tight_layout()
    fig.savefig(figures / "monthly_rates.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    display = summary.copy()
    for col in ["known_late_rate", "mature_late_rate", "late_retained", "ontime_retained"]:
        display[col] = display[col].map(lambda x: f"{x:.2%}" if pd.notna(x) else "N/A")
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Dastak label maturity audit</title><style>
body{{font:16px/1.5 system-ui,sans-serif;max-width:1100px;margin:40px auto;padding:0 20px;color:#20313b}}
h1,h2{{color:#185e65}} img{{max-width:100%}} table{{border-collapse:collapse;font-size:13px}}
td,th{{padding:6px;border-bottom:1px solid #ccd7dc}} </style></head><body>
<h1>Dastak · Label-maturity audit</h1>
<p>Retrospective diagnostic for training and validation approvals only. Known labels in the
extract are compared with labels delivered before each cohort cutoff. Unknown outcomes remain unknown.</p>
<h2>Cohort counts and retention</h2>{display.to_html(border=0)}
<p>Rates use known labels as the denominator. Retention is the fraction of each known class
delivered before the cutoff. The training cutoff is 1 April; validation cutoff is 1 June 2018.</p>
<img src="figures/late_rates.png" alt="Late rates by cohort">
<img src="figures/retention.png" alt="Class-specific label retention">
<h2>Monthly view</h2><img src="figures/monthly_rates.png" alt="Monthly late rates">
<h2>Interpretation</h2><p>Delivery-based maturity can preferentially exclude late orders. Compare
class-specific retention and the two rate definitions before attributing differences to drift.
The extract lacks an outcome-recording timestamp and a verified snapshot time. Retrospective
labels may be incomplete. The diagnostic does not change training eligibility or evaluate the test cohort.</p>
<p>Training's late rate changes from {summary.loc['train', 'known_late_rate']:.2%} among known
labels to {summary.loc['train', 'mature_late_rate']:.2%} after filtering. Validation changes from
{summary.loc['validation', 'known_late_rate']:.2%} to {summary.loc['validation', 'mature_late_rate']:.2%}.
The validation cutoff retains {summary.loc['validation', 'late_retained']:.2%} of known late
orders and {summary.loc['validation', 'ontime_retained']:.2%} of known on-time orders.</p>
<p>Consider a fixed follow-up window and report censoring by approval period. Establish an
observation horizon before final evaluation and keep future outcomes out of training.
Equal follow-up can improve comparability, but outcomes still missing at the horizon remain censored.</p>
</body></html>"""
    (output / "index.html").write_text(html, encoding="utf-8")
    summary.to_csv(output / "summary.csv")
    monthly.to_csv(output / "monthly_summary.csv")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("docs/EDA/label_maturity"))
    args = parser.parse_args()
    try:
        data = classify_maturity(fetch_diagnostic_orders())
        generate_report(data, args.output)
    except (ValueError, OSError, psycopg.Error) as exc:
        print(f"Audit failed: {type(exc).__name__}")
        return 1
    print(f"Label-maturity report written to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
