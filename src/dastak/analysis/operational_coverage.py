"""Audit full-queue outcome coverage on development approvals only.

Run with PYTHONPATH=src: python -m dastak.analysis.operational_coverage
"""

import argparse
import os
from pathlib import Path
from urllib.parse import urlsplit

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import psycopg
from dotenv import dotenv_values

QUERY = """
WITH dev AS (
    SELECT o.order_approved_at AS approved, o.order_delivered_customer_date AS delivered,
           o.order_status, l.late,
           CASE WHEN o.order_approved_at < timestamp '2018-04-01' THEN 'train'
                ELSE 'validation' END AS cohort,
           CASE WHEN o.order_approved_at < timestamp '2018-04-01' THEN timestamp '2018-04-01'
                ELSE timestamp '2018-06-01' END AS cutoff
    FROM dastak.orders o JOIN dastak.order_labels l USING (order_id)
    WHERE o.order_approved_at < timestamp '2018-06-01'
), classified AS (
    SELECT *, CASE
        WHEN late IS NOT NULL AND delivered < approved THEN 'invalid'
        WHEN late IS NOT NULL AND delivered < cutoff AND delivered >= approved AND late = 1 THEN 'late'
        WHEN late IS NOT NULL AND delivered < cutoff AND delivered >= approved AND late = 0 THEN 'on_time'
        WHEN late IS NOT NULL AND delivered >= cutoff THEN 'after_cutoff'
        WHEN late IS NULL AND order_status = 'canceled' THEN 'canceled_in_extract'
        WHEN late IS NULL AND order_status = 'unavailable' THEN 'unavailable_in_extract'
        ELSE 'other_unknown' END AS outcome
    FROM dev
), counts AS (
    SELECT cohort, count(*) AS orders,
           count(*) FILTER (WHERE outcome = 'late') AS late,
           count(*) FILTER (WHERE outcome = 'on_time') AS on_time,
           count(*) FILTER (WHERE outcome = 'after_cutoff') AS after_cutoff,
           count(*) FILTER (WHERE outcome = 'invalid') AS invalid,
           count(*) FILTER (WHERE outcome = 'canceled_in_extract') AS canceled_in_extract,
           count(*) FILTER (WHERE outcome = 'unavailable_in_extract') AS unavailable_in_extract,
           count(*) FILTER (WHERE outcome = 'other_unknown') AS other_unknown
    FROM classified GROUP BY cohort
), daily AS (
    SELECT cohort, approved::date AS day, count(*) AS n FROM dev GROUP BY cohort, approved::date
), slots AS (
    SELECT cohort, sum(least(n, %s)) AS review_slots FROM daily GROUP BY cohort
)
SELECT counts.*, slots.review_slots FROM counts JOIN slots USING (cohort) ORDER BY cohort
"""


def fetch_coverage(daily_capacity=20):
    if not isinstance(daily_capacity, int) or daily_capacity < 1:
        raise ValueError("Daily capacity must be a positive integer")
    url = os.environ.get("DATABASE_URL") or dotenv_values(".env").get("DATABASE_URL", "")
    url = url.replace("postgresql+psycopg://", "postgresql://", 1)
    if urlsplit(url).hostname not in {"localhost", "127.0.0.1", "::1"}:
        raise ValueError("A local PostgreSQL connection is required")
    with psycopg.connect(url, connect_timeout=5) as conn:
        conn.execute("SET TRANSACTION READ ONLY")
        conn.execute("SET LOCAL statement_timeout = '60s'")
        with conn.cursor() as cursor:
            cursor.execute(QUERY, (daily_capacity,))
            return pd.DataFrame(cursor.fetchall(), columns=[col.name for col in cursor.description])


def write_report(table, output, daily_capacity):
    figures = output / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    table.to_csv(output / "coverage.csv", index=False)
    plot = table.set_index("cohort")[["late", "on_time", "after_cutoff", "invalid",
                                      "canceled_in_extract", "unavailable_in_extract", "other_unknown"]]
    fig, ax = plt.subplots(figsize=(9, 4))
    plot.div(table.set_index("cohort").orders, axis=0).mul(100).plot.bar(
        ax=ax, stacked=True, rot=0, colormap="tab20"
    )
    ax.set(title="Full approval queue outcome coverage", ylabel="Percent of approvals", xlabel="Cohort")
    ax.legend(loc="upper left", bbox_to_anchor=(1, 1), fontsize=8)
    fig.tight_layout()
    fig.savefig(figures / "coverage.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Dastak operational coverage</title><style>
body{{font:16px/1.5 system-ui,sans-serif;max-width:1100px;margin:40px auto;padding:0 20px;color:#20313b}}
table{{border-collapse:collapse;font-size:13px}}td,th{{padding:6px;border-bottom:1px solid #ccd7dc}}
img{{max-width:100%}}h1,h2{{color:#185e65}}</style></head><body>
<h1>Dastak · Full-queue coverage audit</h1><p>All approvals in the development periods,
with up to {daily_capacity} review slots per approval day. Outcome categories use each cohort's cutoff.
Cancellation and unavailable statuses are retrospective extract values and lack event timestamps.</p>
<h2>Counts</h2>{table.to_html(index=False, border=0)}
<img src="figures/coverage.png" alt="Outcome coverage by cohort">
<p>Review slots are capacity only. No model scores or full-queue performance metrics were computed.</p>
<p>See <a href="../../BASELINE_RESEARCH.md#operational_evaluation">the operational evaluation policy</a>.</p>
</body></html>"""
    (output / "index.html").write_text(html, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--daily-capacity", type=int, default=20)
    parser.add_argument("--output", type=Path, default=Path("docs/EDA/operational_queue"))
    args = parser.parse_args()
    try:
        table = fetch_coverage(args.daily_capacity)
        write_report(table, args.output, args.daily_capacity)
    except (ValueError, OSError, psycopg.Error) as exc:
        print(f"Coverage audit failed: {type(exc).__name__}")
        return 1
    print(f"Coverage audit written to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
