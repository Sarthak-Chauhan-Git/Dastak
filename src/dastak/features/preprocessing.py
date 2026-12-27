"""Numeric preprocessing for approval-time features.

Fit the returned pipeline on training features only. Item aggregates are opt-in
until their availability at approval has been verified.
"""

import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

from .engineering import APPROVAL_FEATURES, PROMISED_FEATURES

ITEM_FEATURES = ("item_count", "total_price", "total_freight")


def mark_missing_item_totals(frame):
    """Treat rollup totals as missing when no item rows were recorded."""
    result = frame.copy()
    result.loc[result["item_count"] == 0, ["total_price", "total_freight"]] = np.nan
    return result


def build_preprocessor(*, include_item_features=False, include_promised_lead=False):
    """Build an unfitted pipeline with an explicit numeric feature allowlist.

    Input must be a pandas DataFrame. Other columns, including IDs and labels,
    are dropped by the column transformer. Fit on training data only.
    """
    columns = [*APPROVAL_FEATURES]
    if include_promised_lead:
        columns.extend(PROMISED_FEATURES)
    if include_item_features:
        columns.extend(ITEM_FEATURES)
    numeric = Pipeline([
        ("impute", SimpleImputer(strategy="median", add_indicator=True, keep_empty_features=True)),
        ("scale", StandardScaler()),
    ])
    transform = ColumnTransformer(
        [("numeric", numeric, columns)], remainder="drop", verbose_feature_names_out=False
    )
    steps = []
    if include_item_features:
        steps.append(("mark_missing_items", FunctionTransformer(mark_missing_item_totals)))
    steps.append(("features", transform))
    return Pipeline(steps)
