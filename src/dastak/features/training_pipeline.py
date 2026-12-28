"""Cloneable, approval-time training pipelines for the logistics experiment."""

import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.utils.validation import check_is_fitted

from .logistics import CATEGORICAL, NUMERIC, SNAPSHOT_NUMERIC, build_logistics_features

RAW_COLUMNS = (
    "order_id", "order_purchase_timestamp", "order_approved_at",
    "order_estimated_delivery_date", *SNAPSHOT_NUMERIC, *CATEGORICAL,
)
MODEL_NUMERIC = (*NUMERIC, "invalid_numeric_count")
SKEWED = (
    "approval_lag_hours", "item_count", "total_price", "total_freight",
    "total_weight_g", "total_volume_cm3",
)
OTHER_NUMERIC = tuple(c for c in MODEL_NUMERIC if c not in SKEWED)


class LogisticsFeatures(TransformerMixin, BaseEstimator):
    """Build allowlisted features and mark impossible numeric values as missing."""

    def fit(self, X, y=None):
        build_logistics_features(X)
        self.is_fitted_ = True
        return self

    def transform(self, X):
        check_is_fitted(self, "is_fitted_")
        features = build_logistics_features(X).copy()
        invalid_count = np.zeros(len(features), dtype=float)
        for col in (*SNAPSHOT_NUMERIC, "approval_lag_hours"):
            values = features[col].to_numpy(dtype=float)
            invalid = np.isinf(values) | (values < 0)
            if col in ("distance_coverage", "cross_state_fraction"):
                invalid |= values > 1
            if col in ("mean_item_distance_km", "max_distance_km"):
                invalid |= values > np.pi * 6371
            if col in ("item_count", "seller_count", "category_count"):
                invalid |= np.isfinite(values) & (values != np.floor(values))
            invalid_count += invalid
            features.loc[invalid, col] = np.nan
        features["invalid_numeric_count"] = invalid_count
        return features.loc[:, [*MODEL_NUMERIC, *CATEGORICAL]]

    def get_feature_names_out(self, input_features=None):
        return np.asarray([*MODEL_NUMERIC, *CATEGORICAL], dtype=object)


class UpperQuantileClipper(TransformerMixin, BaseEstimator):
    """Cap skewed values using training quantiles and retain clipping indicators."""

    def __init__(self, quantile=0.995):
        self.quantile = quantile

    def fit(self, X, y=None):
        if not 0 < self.quantile <= 1:
            raise ValueError("quantile must be in (0, 1]")
        values = np.asarray(X, dtype=float)
        if values.ndim != 2:
            raise ValueError("Expected a two-dimensional matrix")
        self.n_features_in_ = values.shape[1]
        self.upper_ = np.asarray([
            np.quantile(col[np.isfinite(col)], self.quantile)
            if np.isfinite(col).any() else np.inf for col in values.T
        ])
        return self

    def transform(self, X):
        check_is_fitted(self, "upper_")
        values = np.asarray(X, dtype=float)
        if values.ndim != 2 or values.shape[1] != self.n_features_in_:
            raise ValueError("Unexpected number of features")
        clipped = np.isfinite(values) & (values > self.upper_)
        return np.column_stack([np.minimum(values, self.upper_), clipped.astype(float)])

    def get_feature_names_out(self, input_features=None):
        check_is_fitted(self, "upper_")
        names = (list(input_features) if input_features is not None
                 else [f"x{i}" for i in range(self.n_features_in_)])
        return np.asarray([*names, *(f"{name}_capped" for name in names)], dtype=object)


class ScaleContinuousFeatures(TransformerMixin, BaseEstimator):
    """Scale continuous values while preserving appended binary indicators."""

    def __init__(self, n_continuous):
        self.n_continuous = n_continuous

    def fit(self, X, y=None):
        values = np.asarray(X, dtype=float)
        if (values.ndim != 2 or not isinstance(self.n_continuous, int)
                or not 0 < self.n_continuous <= values.shape[1]):
            raise ValueError("Expected a matrix with continuous features")
        self.n_features_in_ = values.shape[1]
        self.scaler_ = StandardScaler().fit(values[:, :self.n_continuous])
        return self

    def transform(self, X):
        check_is_fitted(self, "scaler_")
        values = np.asarray(X, dtype=float)
        if values.ndim != 2 or values.shape[1] != self.n_features_in_:
            raise ValueError("Unexpected number of features")
        scaled = values.copy()
        scaled[:, :self.n_continuous] = self.scaler_.transform(
            values[:, :self.n_continuous]
        )
        return scaled

    def get_feature_names_out(self, input_features=None):
        check_is_fitted(self, "scaler_")
        names = (list(input_features) if input_features is not None
                 else [f"x{i}" for i in range(self.n_features_in_)])
        if len(names) != self.n_features_in_:
            raise ValueError("Unexpected number of feature names")
        return np.asarray(names, dtype=object)


def make_training_pipeline(estimator=None, *, profile="scaled", quantile=0.995):
    """Build an unfitted pipeline. Replace the passthrough model when training.

    The tree profile skips scaling. Both profiles learn imputation, clipping and
    encoding from the data passed to fit, including within cross-validation folds.
    """
    if profile not in {"scaled", "tree"}:
        raise ValueError("profile must be 'scaled' or 'tree'")

    def numeric_steps(columns, clip=False):
        steps = [("clip", UpperQuantileClipper(quantile))] if clip and quantile is not None else []
        steps.append(("impute", SimpleImputer(
            strategy="median", add_indicator=True, keep_empty_features=True,
        )))
        if profile == "scaled":
            steps.append(("scale", ScaleContinuousFeatures(len(columns))))
        return Pipeline(steps)

    categories = Pipeline([
        ("impute", SimpleImputer(strategy="constant", fill_value="__missing__",
                                 keep_empty_features=True)),
        ("encode", OneHotEncoder(handle_unknown="ignore", sparse_output=False, min_frequency=10)),
    ])
    preprocess = ColumnTransformer([
        ("skewed", numeric_steps(SKEWED, clip=True), list(SKEWED)),
        ("numeric", numeric_steps(OTHER_NUMERIC), list(OTHER_NUMERIC)),
        ("category", categories, list(CATEGORICAL)),
    ], remainder="drop")
    return Pipeline([
        ("features", LogisticsFeatures()),
        ("preprocess", preprocess),
        ("model", "passthrough" if estimator is None else estimator),
    ])
