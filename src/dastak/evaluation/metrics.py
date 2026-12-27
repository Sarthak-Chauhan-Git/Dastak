"""Validation metrics for late-order ranking and review capacity."""

import numpy as np
import pandas as pd
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    precision_recall_fscore_support,
)


def evaluate_predictions(labels, probabilities, order_ids, approved_at, *, daily_capacity=20):
    """Evaluate a labelled cohort. Break equal scores by order ID for repeatability."""
    if daily_capacity < 1:
        raise ValueError("Daily capacity must be positive")
    labels = np.asarray(labels)
    probabilities = np.asarray(probabilities, dtype=float)
    if not len(labels) or set(np.unique(labels)) != {0, 1}:
        raise ValueError("Evaluation requires both binary classes")
    if len(probabilities) != len(labels) or not np.isfinite(probabilities).all():
        raise ValueError("Invalid probabilities")
    if ((probabilities < 0) | (probabilities > 1)).any():
        raise ValueError("Probabilities must be between zero and one")
    queue = pd.DataFrame({"label": labels, "score": probabilities,
                          "order_id": np.asarray(order_ids),
                          "day": pd.to_datetime(np.asarray(approved_at)).normalize()})
    if queue.order_id.isna().any() or queue.order_id.duplicated().any() or queue.day.isna().any():
        raise ValueError("Unique IDs and approval dates are required")
    selected = (queue.sort_values(["day", "score", "order_id"], ascending=[True, False, True])
                .groupby("day", sort=False).head(daily_capacity))
    precision, recall, f1, _ = precision_recall_fscore_support(
        labels, probabilities >= 0.5, average="binary", zero_division=0
    )
    return {
        "orders": len(labels), "late_rate": float(labels.mean()),
        "average_precision": float(average_precision_score(labels, probabilities)),
        "brier": float(brier_score_loss(labels, probabilities)),
        "threshold": 0.5, "precision": float(precision), "recall": float(recall), "f1": float(f1),
        "daily_capacity": daily_capacity, "reviewed": len(selected),
        "capacity_precision": float(selected.label.mean()),
        "capacity_recall": float(selected.label.sum() / labels.sum()),
    }
