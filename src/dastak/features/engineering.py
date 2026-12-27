"""Build approval-time numeric features from source timestamps."""

import numpy as np
import pandas as pd

APPROVAL_FEATURES = (
    "approval_lag_hours", "approval_hour_sin", "approval_hour_cos",
    "approval_weekday_sin", "approval_weekday_cos",
)
PROMISED_FEATURES = ("promised_lead_days",)


def _naive_timestamps(values):
    timestamps = pd.to_datetime(values, format="mixed", errors="raise")
    if not pd.api.types.is_datetime64_dtype(timestamps.dtype):
        raise ValueError("Timestamps must be timezone-naive source values")
    return timestamps


def build_approval_features(orders):
    """Return only approval-time features, preserving the input index.

    Requires order_approved_at and order_purchase_timestamp. Missing purchase
    times yield a missing lag. Missing approvals and negative lags are errors.
    """
    required = {"order_approved_at", "order_purchase_timestamp"}
    if not required.issubset(orders.columns):
        raise ValueError("Approval and purchase timestamp columns are required")
    approved = _naive_timestamps(orders["order_approved_at"])
    purchase = _naive_timestamps(orders["order_purchase_timestamp"])
    if approved.isna().any():
        raise ValueError("Approval timestamps must be present")
    lag = (approved - purchase).dt.total_seconds() / 3600
    if (lag < 0).any():
        raise ValueError("Approval cannot precede purchase")
    hour = (approved.dt.hour + approved.dt.minute / 60 + approved.dt.second / 3600
            + approved.dt.microsecond / 3_600_000_000)
    hour_phase = 2 * np.pi * hour / 24
    weekday_phase = 2 * np.pi * approved.dt.day_of_week / 7
    return pd.DataFrame({
        "approval_lag_hours": lag,
        "approval_hour_sin": np.sin(hour_phase),
        "approval_hour_cos": np.cos(hour_phase),
        "approval_weekday_sin": np.sin(weekday_phase),
        "approval_weekday_cos": np.cos(weekday_phase),
    }, index=orders.index)


def build_extended_approval_features(orders):
    """Add calendar days from approval to the promised delivery date.

    The extract is assumed to retain the promise shown at purchase. Missing
    promises remain missing; negative values indicate an already due promise.
    """
    if "order_estimated_delivery_date" not in orders:
        raise ValueError("Promised delivery timestamp column is required")
    features = build_approval_features(orders)
    approved = _naive_timestamps(orders["order_approved_at"])
    promised = _naive_timestamps(orders["order_estimated_delivery_date"])
    features["promised_lead_days"] = (promised.dt.normalize() - approved.dt.normalize()).dt.days
    return features
