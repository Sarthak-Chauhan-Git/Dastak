"""Descriptive calibration and error slices for a full validation queue."""

import numpy as np
import pandas as pd

from .queue import select_daily_reviews

PROBABILITY_EDGES = [0, 0.01, 0.02, 0.03, 0.05, 0.1, 0.2, 0.5, 1]


def _summary(group):
    known = group.loc[group.late.notna()]
    selected = group.loc[group.reviewed]
    selected_known = selected.loc[selected.late.notna()]
    positives = int((known.late == 1).sum())
    found = int((selected_known.late == 1).sum())
    predicted = known.risk_score >= 0.5
    mean_risk = float(known.risk_score.mean()) if len(known) else None
    late_rate = positives / len(known) if len(known) else None
    return {
        "orders": len(group), "known": len(known), "known_late": positives,
        "coverage": len(known) / len(group),
        "mean_risk": mean_risk, "late_rate": late_rate,
        "risk_minus_rate": mean_risk - late_rate if len(known) else None,
        "brier": float(((known.risk_score - known.late) ** 2).mean()) if len(known) else None,
        "reviewed": len(selected), "reviewed_known": len(selected_known),
        "reviewed_late": found, "missed_known_late": positives - found,
        "conditional_recall": found / positives if positives else None,
        "threshold_tp": int((predicted & (known.late == 1)).sum()),
        "threshold_fp": int((predicted & (known.late == 0)).sum()),
        "threshold_fn": int((~predicted & (known.late == 1)).sum()),
    }


def calibration_diagnostics(orders, probabilities, *, daily_capacity=20):
    """Summarize known outcomes and slices after selecting across the entire queue.

    Returns overall, probability-bin and slice tables. Unknown outcomes consume
    review slots and are excluded from probability error calculations.
    """
    scores = np.asarray(probabilities, dtype=float)
    if scores.ndim != 1 or len(scores) != len(orders) or not len(scores):
        raise ValueError("One probability per nonempty order row is required")
    if "late" not in orders or not orders.late.dropna().isin([0, 1]).all():
        raise ValueError("Outcomes must be binary or missing")
    frame = orders.reset_index(drop=True).copy()
    frame["risk_score"] = scores
    selected = select_daily_reviews(frame, daily_capacity=daily_capacity)
    frame["reviewed"] = frame.index.isin(selected.index)
    approved = pd.to_datetime(frame.order_approved_at, format="mixed")
    promised = pd.to_datetime(frame.order_estimated_delivery_date, format="mixed")
    lead = (promised.dt.normalize() - approved.dt.normalize()).dt.days
    frame["month"] = approved.dt.strftime("%Y-%m")
    frame["weekday"] = approved.dt.day_name()
    frame["lead_days"] = pd.cut(lead, [-np.inf, -1, 7, 14, 21, np.inf],
                                labels=["negative", "0-7", "8-14", "15-21", "22+"]
                                ).astype("string").fillna("missing")
    frame["risk_bin"] = pd.cut(frame.risk_score, PROBABILITY_EDGES, include_lowest=True)
    bins = [{"risk_bin": str(key), **_summary(group)}
            for key, group in frame.groupby("risk_bin", observed=True, sort=True)]
    slices = []
    for dimension in ("month", "weekday", "lead_days"):
        for key, group in frame.groupby(dimension, observed=True, sort=True):
            slices.append({"dimension": dimension, "slice": str(key), **_summary(group)})
    return _summary(frame), pd.DataFrame(bins), pd.DataFrame(slices)
