"""Evaluate a daily review queue without imputing unknown outcomes."""

import numpy as np
from sklearn.metrics import average_precision_score, brier_score_loss

from .queue import select_daily_reviews


def evaluate_full_queue(orders, probabilities, *, daily_capacity=20):
    """Return coverage and conditional metrics after ranking every approval.

    The optional labels in orders are named late. Unknown labels remain missing.
    Probabilities must be in the same row order as orders.
    """
    scores = np.asarray(probabilities, dtype=float)
    if scores.ndim != 1 or len(scores) != len(orders) or not len(scores):
        raise ValueError("One probability per nonempty order row is required")
    if not np.isfinite(scores).all() or ((scores < 0) | (scores > 1)).any():
        raise ValueError("Probabilities must be finite and between zero and one")
    if "late" not in orders or not orders.late.dropna().isin([0, 1]).all():
        raise ValueError("Outcomes must be binary or missing")
    queue = orders.copy()
    queue["risk_score"] = scores
    selected = select_daily_reviews(queue, daily_capacity=daily_capacity)
    known = queue.late.notna()
    selected_known = selected.late.notna()
    positives = int((queue.late == 1).sum())
    found = int((selected.late == 1).sum())
    n_selected_known = int(selected_known.sum())
    n_known = int(known.sum())
    both_classes = queue.loc[known, "late"].nunique() == 2
    return {
        "orders": len(queue), "known_outcomes": n_known, "unknown_outcomes": len(queue) - n_known,
        "outcome_coverage": n_known / len(queue), "known_late": positives,
        "daily_capacity": daily_capacity, "reviewed": len(selected),
        "reviewed_known": n_selected_known, "reviewed_unknown": len(selected) - n_selected_known,
        "reviewed_outcome_coverage": n_selected_known / len(selected),
        "reviewed_known_late": found, "observed_yield": found / len(selected),
        "conditional_precision": found / n_selected_known if n_selected_known else None,
        "conditional_recall": found / positives if positives else None,
        "known_average_precision": float(average_precision_score(queue.loc[known, "late"], scores[known]))
        if both_classes else None,
        "known_brier": float(brier_score_loss(queue.loc[known, "late"], scores[known]))
        if n_known else None,
    }
