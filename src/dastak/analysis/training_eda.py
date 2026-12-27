"""Generate a training-only EDA report from local PostgreSQL.

Run from the repository root with PYTHONPATH=src:
    python -m dastak.analysis.training_eda
Outputs are written to docs/EDA. No preprocessing is fitted.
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

QUERY = """
SELECT o.order_id, o.order_approved_at, o.order_purchase_timestamp,
       r.item_count, r.total_price, r.total_freight, l.late
FROM dastak.orders AS o
JOIN dastak.order_rollup AS r USING (order_id)
JOIN dastak.order_labels AS l USING (order_id)
WHERE o.order_approved_at < timestamp '2018-04-01'
  AND l.late IS NOT NULL
  AND o.order_delivered_customer_date < timestamp '2018-04-01'
"""
FEATURES = ["approval_lag_hours", "item_count", "total_price", "total_freight"]


def fetch_training():
    """Read only the mature training cohort. Never export order identifiers."""
    url = os.environ.get("DATABASE_URL") or dotenv_values(".env").get("DATABASE_URL", "")
    url = url.replace("postgresql+psycopg://", "postgresql://", 1)
    if urlsplit(url).hostname not in {"localhost", "127.0.0.1", "::1"}:
        raise ValueError("A local PostgreSQL connection is required")
    with psycopg.connect(url, connect_timeout=5) as conn:
        conn.execute("SET TRANSACTION READ ONLY")
        conn.execute("SET LOCAL statement_timeout = '60s'")
        with conn.cursor() as cursor:
            cursor.execute(QUERY)
            columns = [column.name for column in cursor.description]
            return pd.DataFrame(cursor.fetchall(), columns=columns)


def prepare_training(raw):
    """Make analysis columns while preserving missing item totals as missing."""
    if raw.empty or raw.order_id.isna().any() or raw.order_id.duplicated().any():
        raise ValueError("Training orders must be nonempty with unique IDs")
    if not raw.late.isin([0, 1]).all():
        raise ValueError("Training labels must be known and binary")
    data = raw.copy()
    data["approved"] = pd.to_datetime(data.order_approved_at)
    purchase = pd.to_datetime(data.order_purchase_timestamp)
    if data.approved.isna().any() or (data.approved >= pd.Timestamp("2018-04-01")).any():
        raise ValueError("Only training approvals are permitted")
    data["approval_lag_hours"] = (data.approved - purchase).dt.total_seconds() / 3600
    for col in ["item_count", "total_price", "total_freight"]:
        data[col] = pd.to_numeric(data[col], errors="raise").astype(float)
    # The rollup uses zero totals for orders with no recorded item rows.
    data.loc[data.item_count == 0, ["total_price", "total_freight"]] = np.nan
    return data[["approved", "late", *FEATURES]]


def outlier_summary(data):
    """Count values outside Tukey's 1.5 IQR fences without removing them."""
    rows = []
    for col in FEATURES:
        values = data[col].dropna()
        if values.empty:
            rows.append({"feature": col, "lower_fence": np.nan, "upper_fence": np.nan,
                         "flagged": 0, "flagged_pct": np.nan})
            continue
        q1, q3 = values.quantile([0.25, 0.75])
        iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        flagged = int(((values < lower) | (values > upper)).sum())
        rows.append({"feature": col, "lower_fence": lower, "upper_fence": upper,
                     "flagged": flagged, "flagged_pct": 100 * flagged / len(values)})
    return pd.DataFrame(rows).set_index("feature")


def save_figure(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def generate_report(data, output):
    figures = output / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    plt.style.use("seaborn-v0_8-whitegrid")

    fig, ax = plt.subplots(figsize=(7, 4))
    counts = data.late.value_counts().reindex([0, 1], fill_value=0)
    ax.bar(["On time", "Late"], counts, color=["#287c83", "#d66c42"])
    ax.bar_label(ax.containers[0], fmt="%d")
    ax.set(title="Training labels", ylabel="Orders")
    save_figure(fig, figures / "labels.png")

    fig, ax = plt.subplots(figsize=(10, 4))
    monthly = data.groupby(data.approved.dt.to_period("M")).size()
    ax.plot(monthly.index.to_timestamp(), monthly.values, marker="o", color="#287c83")
    ax.set(title="Mature training orders by approval month", ylabel="Orders", xlabel="Month")
    fig.autofmt_xdate()
    save_figure(fig, figures / "monthly.png")

    fig, ax = plt.subplots(figsize=(8, 4))
    missing = data[FEATURES].isna().mean().mul(100)
    ax.barh(missing.index, missing.values, color="#287c83")
    ax.set(title="Missing feature values", xlabel="Percent of training orders")
    save_figure(fig, figures / "missingness.png")

    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    for ax, col in zip(axes, ["item_count", "total_price", "total_freight"], strict=True):
        values = data[col].dropna()
        if col != "item_count":
            values = np.log1p(values)
        ax.hist(values, bins=40, color="#287c83", edgecolor="white")
        ax.set(title=col, xlabel="log(1 + value)" if col != "item_count" else "Items", ylabel="Orders")
    save_figure(fig, figures / "distributions.png")

    fig, ax = plt.subplots(figsize=(7, 5))
    corr = data[[*FEATURES, "late"]].corr()
    image = ax.imshow(corr, vmin=-1, vmax=1, cmap="RdBu_r")
    ax.set_xticks(range(len(corr)), corr.columns, rotation=35, ha="right")
    ax.set_yticks(range(len(corr)), corr.index)
    for i in range(len(corr)):
        for j in range(len(corr)):
            ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", fontsize=9)
    fig.colorbar(image, ax=ax, label="Pearson correlation")
    ax.set_title("Training correlations")
    save_figure(fig, figures / "correlations.png")

    summary = data[FEATURES].describe(percentiles=[0.25, 0.5, 0.75, 0.99]).T
    fences = outlier_summary(data)
    rate = float(data.late.mean()) * 100
    missing_items = int((data.item_count == 0).sum())
    missing_table = pd.DataFrame({"missing": data[FEATURES].isna().sum(),
                                  "percent": missing}).round(2).to_html(border=0)
    price_median = data.total_price.median()
    price_p99 = data.total_price.quantile(0.99)
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Dastak training EDA</title>
<style>body{{font:16px/1.55 system-ui,sans-serif;max-width:1000px;margin:40px auto;padding:0 22px;color:#20313b}}
h1,h2{{color:#185e65}} img{{max-width:100%;height:auto}} table{{border-collapse:collapse;font-size:14px}}
td,th{{padding:6px 12px;border-bottom:1px solid #ccd7dc;text-align:right}} section{{margin:32px 0}}
.note{{background:#eef5f5;padding:14px;border-left:4px solid #287c83}}</style></head><body>
<h1>Dastak · Training exploratory analysis</h1>
<p class="note">Mature training cohort only. Approvals before 1 April 2018 and labels
available before that cutoff. Validation and test outcomes are excluded.</p>
<section><h2>1. Cohort overview</h2><p>{len(data):,} orders, {rate:.2f}% late.
{missing_items:,} orders have no recorded items.</p><img src="figures/labels.png" alt="Label counts">
<img src="figures/monthly.png" alt="Monthly mature training order counts"></section>
<section><h2>2. Missingness</h2><img src="figures/missingness.png" alt="Missing feature percentages">
<p>Zero-item orders have missing monetary totals for this analysis.</p>{missing_table}
<p>Missingness in the mature training cohort may differ from the full order population.</p></section>
<section><h2>3. Distributions</h2><img src="figures/distributions.png" alt="Item and monetary distributions">
<p>Price and freight use log(1 + value) for display. No observations were clipped.</p>
{summary.round(2).to_html(border=0)}</section>
<section><h2>4. Potential outliers</h2><p>Flags use the 1.5 × IQR rule on observed training values.
These values may be valid orders. No rows were removed.</p>{fences.round(2).to_html(border=0)}</section>
<section><h2>5. Relationships</h2><img src="figures/correlations.png" alt="Feature correlation heatmap">
<p>Correlations use available pairs. They describe linear association and do not establish causation.</p></section>
<section><h2>6. Preprocessing recommendations</h2><ul>
<li>Late orders represent {rate:.2f}% of this cohort. Compare against a constant baseline and use precision-recall metrics.</li>
<li>Median total price is {price_median:.2f}; the 99th percentile is {price_p99:.2f}. Inspect the long tail before choosing a transformation.</li>
<li>When item-count quartiles coincide, the IQR rule flags every count above one. Multi-item orders can be valid.</li>
<li>Check missing item records in the full approved population before selecting an imputation rule.</li>
<li>Fit imputers and scalers on training data only. Reuse them for later cohorts.</li>
<li>Verify item availability at approval before using item aggregates as predictors.</li></ul>
<p>Label maturity filtering can favor faster deliveries. Delivery time is a proxy for label availability.
This simulated cohort does not represent all approved orders.</p></section>
</body></html>"""
    (output / "index.html").write_text(html, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("docs/EDA"))
    args = parser.parse_args()
    try:
        data = prepare_training(fetch_training())
        generate_report(data, args.output)
    except (ValueError, OSError, psycopg.Error) as exc:
        # Avoid displaying connection details or raw records.
        print(f"EDA failed: {type(exc).__name__}")
        return 1
    print(f"Report generated in {args.output} for {len(data):,} training orders")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
