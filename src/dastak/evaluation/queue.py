"""Daily review selection over all approved orders, independent of labels."""

import numpy as np
import pandas as pd


def select_daily_reviews(orders, *, daily_capacity=20):
    """Select up to capacity per approval day, breaking ties by order ID."""
    if not isinstance(daily_capacity, int) or daily_capacity < 1:
        raise ValueError("Daily capacity must be a positive integer")
    required = {"order_id", "order_approved_at", "risk_score"}
    if not required.issubset(orders.columns):
        raise ValueError("Order IDs, approval timestamps and risk scores are required")
    queue = orders.copy()
    approved = pd.to_datetime(queue.order_approved_at, format="mixed")
    scores = pd.to_numeric(queue.risk_score, errors="raise")
    if queue.order_id.isna().any() or queue.order_id.duplicated().any() or approved.isna().any():
        raise ValueError("Unique IDs and approval timestamps are required")
    if not np.isfinite(scores).all() or not scores.between(0, 1).all():
        raise ValueError("Risk scores must be finite probabilities")
    queue["approval_day"] = approved.dt.normalize()
    queue["risk_score"] = scores
    return (queue.sort_values(["approval_day", "risk_score", "order_id"], ascending=[True, False, True])
            .groupby("approval_day", sort=False).head(daily_capacity))
