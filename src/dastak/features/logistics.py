"""Experimental approval-time feature fusion for the logistics snapshot."""

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .engineering import (
    APPROVAL_FEATURES,
    PROMISED_FEATURES,
    build_extended_approval_features,
)

SNAPSHOT_NUMERIC = (
    "item_count", "seller_count", "total_price", "total_freight", "total_weight_g",
    "total_volume_cm3", "category_count", "mean_item_distance_km", "max_distance_km",
    "distance_coverage", "cross_state_fraction",
)
CATEGORICAL = ("customer_state", "primary_category")
NUMERIC = (*APPROVAL_FEATURES, *PROMISED_FEATURES, "approval_lag_invalid", *SNAPSHOT_NUMERIC)


def build_logistics_features(orders):
    """Build one feature row per approved order. Snapshot fields are experimental."""
    required = {
        "order_id", "order_approved_at", "order_purchase_timestamp",
        "order_estimated_delivery_date", *SNAPSHOT_NUMERIC, *CATEGORICAL,
    }
    if not required.issubset(orders.columns):
        raise ValueError("Missing logistics input columns")
    if orders["order_id"].isna().any() or orders["order_id"].duplicated().any():
        raise ValueError("Expected one row per order")
    source = orders.copy()
    approved = pd.to_datetime(source["order_approved_at"], format="mixed", errors="raise")
    purchased = pd.to_datetime(source["order_purchase_timestamp"], format="mixed", errors="raise")
    invalid = purchased > approved
    # An impossible lag becomes missing and is flagged, preserving queue coverage.
    source.loc[invalid, "order_purchase_timestamp"] = pd.NaT
    features = build_extended_approval_features(source)
    features["approval_lag_invalid"] = invalid.astype(float)
    for col in SNAPSHOT_NUMERIC:
        features[col] = pd.to_numeric(source[col], errors="raise").astype(float)
    for col in CATEGORICAL:
        features[col] = source[col].astype(object).where(source[col].notna(), np.nan)
    return features.loc[:, [*NUMERIC, *CATEGORICAL]]


def build_logistics_preprocessor():
    """Return an unfitted transformer. Fit on the training partition only."""
    numeric = Pipeline([
        ("impute", SimpleImputer(strategy="median", add_indicator=True, keep_empty_features=True)),
        ("scale", StandardScaler()),
    ])
    categorical = Pipeline([
        ("impute", SimpleImputer(strategy="constant", fill_value="__missing__",
                                 keep_empty_features=True)),
        ("encode", OneHotEncoder(handle_unknown="ignore", sparse_output=False, min_frequency=10)),
    ])
    return ColumnTransformer(
        [("numeric", numeric, list(NUMERIC)), ("category", categorical, list(CATEGORICAL))],
        remainder="drop",
    )
